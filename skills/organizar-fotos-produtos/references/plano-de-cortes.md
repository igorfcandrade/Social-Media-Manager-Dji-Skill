# Contrato do executor local

Ler apenas quando o caso autoriza cortes locais. `scripts/executar_cortes.py` transforma
um plano fechado em derivados; não seleciona, não julga a composição e não atualiza o catálogo.
Requer Python 3 com Pillow. Não fixar caminhos de ambientes temporários de outra sessão.

Entrada suportada: **PNG RGB de 8 bits já orientado**, com perfil ICC ou sRGB conhecido. RAW, HEIC,
transparência e cor desconhecida exigem preparação/verificação própria antes deste passo.
Não converter nem atribuir um perfil apenas para fazer o programa aceitar a fonte.
Só aceita os blocos PNG IHDR, IDAT, IEND, iCCP, sRGB e eXIf técnico suportado. Outros blocos,
incluindo texto, XMP, gAMA/cHRM e pHYs, são recusados por este executor limitado; isso não significa
que sejam inválidos. Não remover autoria/proveniência para contornar a recusa. Este executor
não promete remover rótulos de IA atribuídos por plataformas.

```json
{
  "schema": 1,
  "fontes": [{
    "id": "fonte-01", "ficheiro": "/caminho/real/fonte.png",
    "sha256": "HASH_REAL", "dimensoes": [2400, 3200]
  }],
  "vistas": [{
    "id": "01", "funcao": "geral", "assunto": "Conjunto completo",
    "fonte_id": "fonte-01", "observacao": "Critério visual concreto a rever",
    "formatos": [{
      "id": "1x1", "corte_xyxy": [0, 400, 2400, 2800],
      "saida_wh": [1080, 1080]
    }]
  }],
  "omitidos": [],
  "estado": "planeado; aguarda execução e revisão"
}
```

O exemplo demonstra a estrutura; não é um enquadramento recomendado. Repetir `formatos`
com as caixas realmente decididas para `1x1`, `3x4` e `9x16`. O programa aceita apenas os
formatos enumerados, com dimensões proporcionais e sem ampliação; não exige preencher os três
se o plano declarar uma omissão. IDs e pares vista/formato têm de ser únicos.

```bash
python3 scripts/executar_cortes.py /caminho/plano.json --destino /caminho/entrega-nova
```

Antes de criar a entrega, valida todas as fontes e caixas. Produz PNG por vista/formato,
`plano.json` e `execucao.json` com hashes e estado técnico. A mesma chamada reutiliza a entrega
apenas se o plano, executor, versão do Pillow e ficheiros registados continuarem intactos.
Usar uma pasta exclusiva para esta saída; galeria e catálogo são integrados no pacote separado.
Destino de outra versão,
ficheiro em falta ou alterado: recusa, sem sobrescrever. Resolver a causa ou usar uma nova versão.

Faz somente corte e redução Lanczos, conservando a informação de cor suportada. O resultado
continua **por rever visualmente**; sucesso técnico não comprova assunto completo, foco, margens,
direitos ou aprovação. Integrar os registos no catálogo existente e usar a galeria/ZIP do fluxo
de entrega; não manter este plano temporário como outra biblioteca de ativos.
