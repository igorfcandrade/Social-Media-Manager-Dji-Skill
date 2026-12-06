"""Testes observáveis do executor portátil; executar com unittest discover."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

try:
    from PIL import Image, ImageCms, PngImagePlugin
except ImportError:
    Image = None

SCRIPT = Path(__file__).resolve().parents[1]/'skills/organizar-fotos-produtos/scripts/executar_cortes.py'
if Image:
    spec = importlib.util.spec_from_file_location('executar_cortes', SCRIPT)
    executor = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(executor)


@unittest.skipUnless(Image, 'Pillow ausente: testes do executor de cortes não executados')
class Crops(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.input = self.root/'source.png'
        self.image = Image.new('RGB', (80, 96))
        self.image.putdata([(x*3, y*2, (x+y)%256) for y in range(96) for x in range(80)])
        self.save()
        self.plan = {'schema': 1, 'fontes': [{'id': 'source', 'ficheiro': 'source.png', 'sha256': self.hash(), 'dimensoes': [80,96]}],
                     'vistas': [{'id': 'geral', 'funcao': 'geral', 'assunto': 'motivo geométrico', 'fonte_id': 'source',
                                 'formatos': [{'id': '3x4', 'corte_xyxy': [4,8,64,88], 'saida_wh': [30,40]}]}]}
        self.output = self.root/'output'
        self.planpath = self.root/'plan.json'

    def save(self, image=None, **kwargs):
        info = PngImagePlugin.PngInfo()
        info.add(b'sRGB', b'\x02')
        (image or self.image).save(self.input, pnginfo=info, **kwargs)

    def hash(self):
        return hashlib.sha256(self.input.read_bytes()).hexdigest()

    def run_plan(self):
        self.planpath.write_text(json.dumps(self.plan))
        return executor.run(self.planpath, self.output)

    def rejected(self, reason):
        with self.assertRaisesRegex((ValueError, OSError), reason):
            self.run_plan()
        self.assertFalse(self.output.exists())
        self.assertFalse(list(self.root.glob('.cortes-*')))

    def test_pixels_color_original_and_reuse(self):
        original = self.input.read_bytes()
        self.run_plan()
        with Image.open(self.output/'geral-3x4.png') as actual:
            expected = self.image.crop((4,8,64,88)).resize((30,40), Image.Resampling.LANCZOS)
            self.assertEqual(actual.tobytes(), expected.tobytes())
            self.assertEqual(actual.info['srgb'], 2)
        self.assertEqual(self.input.read_bytes(), original)
        self.assertEqual(self.run_plan()['estado'], 'reutilizado')
        manifest = json.loads((self.output/'execucao.json').read_text())
        self.assertEqual(manifest['ficheiros'][0]['revisao_visual'], 'pendente')

    def test_invalid_plans_no_partial(self):
        valid = copy.deepcopy(self.plan)
        for field, value, reason in [('corte_xyxy', [-1,8,59,88], 'caixa'), ('corte_xyxy', [4,8,63,88], 'proporção'), ('saida_wh', [90,120], 'ampliação'), ('saida_wh', [30,41], 'proporção')]:
            with self.subTest(field=field, value=value):
                self.plan = copy.deepcopy(valid)
                # The first job remains valid: the second must block all writing.
                self.plan['vistas'][0]['formatos'].append({'id':'1x1','corte_xyxy':[0,0,40,40],'saida_wh':[20,20]})
                self.plan['vistas'][0]['formatos'][0][field] = value
                self.rejected(reason)
        self.plan = valid
        self.plan['fontes'][0]['sha256'] = '0'*64
        self.rejected('hash')

    def test_ids_dimensions_and_duplicates(self):
        valid = copy.deepcopy(self.plan)
        for mutate in [lambda p:p['vistas'][0].update(id='../escape'), lambda p:p['vistas'].append(copy.deepcopy(p['vistas'][0])), lambda p:p['vistas'][0]['formatos'].append(copy.deepcopy(p['vistas'][0]['formatos'][0])), lambda p:p['fontes'][0].update(dimensoes=[81,96])]:
            self.plan = copy.deepcopy(valid)
            mutate(self.plan)
            self.rejected('ID|repetido|dimensões')

    def test_reject_unsupported_inputs(self):
        for kind in ('rgba','unknown','text','orientation','authorship'):
            with self.subTest(kind=kind):
                if kind == 'rgba':
                    self.save(self.image.convert('RGBA'))
                elif kind == 'unknown':
                    self.image.save(self.input)
                elif kind == 'text':
                    info = PngImagePlugin.PngInfo(); info.add_text('ColorSpace','Display P3'); self.image.save(self.input,pnginfo=info)
                else:
                    exif = Image.Exif(); exif[274 if kind == 'orientation' else 315] = 6 if kind == 'orientation' else 'Author'
                    self.save(exif=exif)
                self.plan['fontes'][0]['sha256'] = self.hash()
                self.rejected('RGB|desconhecida|sem tratamento|orientação|EXIF')

    def test_icc_and_technical_exif(self):
        icc = ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
        self.image.save(self.input, icc_profile=icc)
        self.plan['fontes'][0]['sha256'] = self.hash()
        self.run_plan()
        with Image.open(self.output/'geral-3x4.png') as image:
            self.assertEqual(image.info['icc_profile'], icc)

    def test_technical_exif_color(self):
        exif = Image.Exif(); exif[34665] = {40961:1,40962:80,40963:96}; exif[274] = 1
        self.image.save(self.input, exif=exif)
        self.plan['fontes'][0]['sha256'] = self.hash()
        self.run_plan()
        with Image.open(self.output/'geral-3x4.png') as image:
            self.assertEqual(image.info['srgb'], 0)
            self.assertFalse(image.getexif())

    def test_existing_changed_missing_and_other_plan(self):
        self.run_plan()
        file = self.output/'geral-3x4.png'
        original = file.read_bytes()
        file.write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'alterada'): self.run_plan()
        file.unlink()
        with self.assertRaisesRegex(ValueError, 'divergente'): self.run_plan()
        file.write_bytes(original)
        self.plan['nota'] = 'outro plano'
        with self.assertRaisesRegex(ValueError, 'outro plano'): self.run_plan()

    def test_write_failure_removes_partial(self):
        with patch.object(Image.Image, 'save', side_effect=OSError('disk failure')):
            self.rejected('disk failure')


if __name__ == '__main__':
    unittest.main()
