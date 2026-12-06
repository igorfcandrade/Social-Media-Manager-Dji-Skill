#!/usr/bin/env python3
"""Executa plano schema=1: PNG RGB orientado, crop + resize LANCZOS.

Uso: python executar_cortes.py plano.json --destino pasta_nova
Requer Pillow. Apenas PNG RGB 8 bits. Não converte cor, não retoca nem aprova composição. Só admite
chunks PNG conhecidos; autoria, proveniência, EXIF não técnico/XMP ou outros metadados
sem tratamento explícito são recusados, nunca eliminados silenciosamente.
"""
import argparse
import hashlib
import io
import json
import re
import shutil
import struct
import tempfile
from pathlib import Path

from PIL import Image, ImageCms, PngImagePlugin, __version__ as PILLOW_VERSION

VERSION = '1'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def identifier(value):
    require(isinstance(value, str) and re.fullmatch(r'[A-Za-z0-9_-]{1,100}', value), 'ID inseguro')
    return value


def integers(value, length):
    return isinstance(value, list) and len(value) == length and all(type(x) is int for x in value)


def source(data):
    require(data[:8] == b'\x89PNG\r\n\x1a\n', 'fonte não PNG')
    pos, chunks = 8, []
    # Whitelist deliberately narrow: no arbitrary ancillary metadata is discarded.
    allowed = {b'IHDR', b'IDAT', b'IEND', b'iCCP', b'sRGB', b'eXIf'}
    while pos < len(data):
        require(pos + 12 <= len(data), 'PNG truncado')
        size = struct.unpack('>I', data[pos:pos+4])[0]
        kind = data[pos+4:pos+8]
        require(pos + size + 12 <= len(data), 'PNG truncado')
        require(kind in allowed, 'metadados/chunk sem tratamento: ' + kind.decode('ascii', 'replace'))
        if kind == b'IHDR':
            require(size == 13 and data[pos+16:pos+18] == b'\x08\x02', 'só PNG RGB 8 bits sem transparência')
        chunks.append(kind)
        pos += size + 12
        if kind == b'IEND':
            break
    require(pos == len(data) and chunks.count(b'IEND') == 1, 'PNG com dados adicionais ou incompleto')
    require(chunks.count(b'IHDR') == 1 and chunks.count(b'eXIf') <= 1, 'PNG com cabeçalho/EXIF duplicado')
    require(chunks.count(b'sRGB') <= 1 and chunks.count(b'iCCP') <= 1, 'cor duplicada')
    require(not (b'sRGB' in chunks and b'iCCP' in chunks), 'declarações de cor ambíguas')
    with Image.open(io.BytesIO(data)) as check:
        check.verify()
    image = Image.open(io.BytesIO(data))
    image.load()
    require(image.format == 'PNG' and image.mode == 'RGB', 'só PNG RGB já orientado')
    exif = image.getexif()
    require(set(exif) <= {274, 256, 257, 34665}, 'EXIF de autoria/proveniência ou não suportado')
    require(exif.get(274, 1) == 1, 'orientação não normalizada')
    require(exif.get(256, image.width) == image.width and exif.get(257, image.height) == image.height, 'dimensões EXIF divergentes')
    technical = exif.get_ifd(34665) if 34665 in exif else {}
    require(set(technical) <= {40961, 40962, 40963}, 'EXIF não suportado')
    require(technical.get(40962, image.width) == image.width and technical.get(40963, image.height) == image.height, 'dimensões EXIF divergentes')
    require(technical.get(40961, 1) == 1, 'cor EXIF desconhecida')
    icc = image.info.get('icc_profile')
    if icc:
        try:
            profile = ImageCms.ImageCmsProfile(io.BytesIO(icc))
            require(profile.profile.xcolor_space.strip() == 'RGB', 'perfil ICC não RGB')
        except (OSError, TypeError) as error:
            raise ValueError('perfil ICC inválido') from error
        color = {'metodo': 'ICC preservado sem conversão', 'icc_sha256': digest(icc)}
    else:
        require(('srgb' in image.info and image.info['srgb'] in range(4)) or technical.get(40961) == 1, 'cor desconhecida: requer ICC válido ou sRGB')
        color = {'metodo': 'chunk sRGB preservado', 'srgb_intent': image.info.get('srgb', 0)}
    color['exif_tecnico'] = 'validado; orientação 1/dimensões incorporadas nos píxeis; cor explícita na saída' if exif else 'ausente'
    return image, icc, color


def run(plan_path, output):
    plan_path, output = Path(plan_path).resolve(), Path(output).absolute()
    raw = plan_path.read_bytes()
    plan = json.loads(raw)
    require(isinstance(plan, dict) and type(plan.get('schema')) is int and plan['schema'] == 1, 'schema inválido')
    require(isinstance(plan.get('fontes'), list) and plan['fontes'], 'sem fontes')
    require(isinstance(plan.get('vistas'), list) and plan['vistas'], 'sem vistas')
    sources = {}
    for item in plan['fontes']:
        require(isinstance(item, dict), 'fonte inválida')
        sid = identifier(item['id'])
        require(sid not in sources, 'ID de fonte repetido')
        path = Path(item['ficheiro'])
        if not path.is_absolute():
            path = plan_path.parent / path
        path = path.resolve()
        data = path.read_bytes()
        require(digest(data) == item['sha256'], 'fonte alterada/hash divergente')
        image, icc, color = source(data)
        require(integers(item['dimensoes'], 2) and list(image.size) == item['dimensoes'], 'dimensões divergentes')
        sources[sid] = (item, path, image, icc, color)
    jobs, views = [], set()
    for view in plan['vistas']:
        require(isinstance(view, dict), 'vista inválida')
        vid = identifier(view['id'])
        require(vid not in views, 'ID de vista repetido')
        views.add(vid)
        require(isinstance(view.get('funcao'), str) and view['funcao'].strip() and isinstance(view.get('assunto'), str) and view['assunto'].strip(), 'vista sem decisão editorial')
        require(view['fonte_id'] in sources, 'fonte_id inexistente')
        src = sources[view['fonte_id']]
        require(isinstance(view.get('formatos'), list) and view['formatos'], 'vista sem formatos')
        formats = set()
        for fmt in view['formatos']:
            require(isinstance(fmt, dict), 'formato inválido')
            fid = fmt['id']
            require(isinstance(fid, str) and fid in ('1x1', '3x4', '9x16'), 'formato não suportado')
            require(fid not in formats, 'formato repetido')
            formats.add(fid)
            box, size = fmt['corte_xyxy'], fmt['saida_wh']
            require(integers(box, 4) and integers(size, 2), 'caixa/saída deve conter inteiros')
            x0, y0, x1, y1 = box
            w, h = size
            require(0 <= x0 < x1 <= src[2].width and 0 <= y0 < y1 <= src[2].height, 'caixa fora da fonte')
            require(w > 0 and h > 0, 'saída inválida')
            rw, rh = map(int, fid.split('x'))
            require(w * rh == h * rw and (x1-x0) * h == (y1-y0) * w, 'proporção incorreta')
            require(w <= x1-x0 and h <= y1-y0, 'ampliação recusada')
            jobs.append((view, fmt, src))
    signature = {'executor_versao': VERSION, 'pillow_versao': PILLOW_VERSION,
                 'executor_sha256': digest(Path(__file__).read_bytes()), 'plano_sha256': digest(raw)}
    expected = {f"{v['id']}-{f['id']}.png" for v, f, _ in jobs}
    if output.exists() or output.is_symlink():
        require(output.is_dir() and not output.is_symlink(), 'destino inválido')
        previous = json.loads((output/'execucao.json').read_bytes())
        require(all(previous.get(k) == v for k, v in signature.items()), 'destino pertence a outro plano/versão')
        require({x['ficheiro'] for x in previous['ficheiros']} == expected and len(previous['ficheiros']) == len(jobs), 'registo incompleto')
        require({p.name for p in output.iterdir()} == expected | {'execucao.json', 'plano.json'}, 'conteúdo do destino divergente')
        require((output/'plano.json').read_bytes() == raw, 'plano guardado alterado')
        for record in previous['ficheiros']:
            path = output/record['ficheiro']
            require(not path.is_symlink() and digest(path.read_bytes()) == record['sha256'], 'saída existente alterada')
        return {'estado': 'reutilizado', 'ficheiros': len(jobs), 'destino': str(output)}
    output.parent.mkdir(parents=True, exist_ok=True)
    temp = Path(tempfile.mkdtemp(prefix='.cortes-', dir=output.parent))
    try:
        records = []
        for view, fmt, (item, path, image, icc, color) in jobs:
            result = image.crop(tuple(fmt['corte_xyxy'])).resize(tuple(fmt['saida_wh']), Image.Resampling.LANCZOS)
            result.info.clear()
            info = PngImagePlugin.PngInfo()
            if not icc:
                info.add(b'sRGB', bytes([color['srgb_intent']]))
            name = f"{view['id']}-{fmt['id']}.png"
            result.save(temp/name, format='PNG', pnginfo=info, icc_profile=icc)
            records.append({'vista': view['id'], 'formato': fmt['id'], 'fonte_id': item['id'],
                            'fonte_sha256': item['sha256'], 'corte_xyxy': fmt['corte_xyxy'],
                            'saida_wh': fmt['saida_wh'], 'ficheiro': name, 'sha256': digest((temp/name).read_bytes()),
                            'cor': color, 'revisao_visual': 'pendente', 'aprovacao_humana': 'pendente'})
        require(all(digest(p.read_bytes()) == i['sha256'] for i, p, *_ in sources.values()), 'fonte mudou durante execução')
        require(plan_path.read_bytes() == raw, 'plano mudou durante execução')
        manifest = dict(signature, estado='executado; aguarda revisão visual', ficheiros=records, omitidos=plan.get('omitidos', []))
        (temp/'execucao.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
        (temp/'plano.json').write_bytes(raw)
        require(not output.exists() and not output.is_symlink(), 'destino criado durante execução')
        temp.rename(output)
    finally:
        if temp.exists():
            shutil.rmtree(temp)
    return {'estado': 'executado; aguarda revisão visual', 'ficheiros': len(jobs), 'destino': str(output)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plano', type=Path)
    parser.add_argument('--destino', type=Path, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(run(args.plano, args.destino), ensure_ascii=False))
    except (ValueError, KeyError, TypeError, OSError, SyntaxError) as error:
        parser.exit(2, f'Plano/execução recusado: {error}\n')


if __name__ == '__main__':
    main()
