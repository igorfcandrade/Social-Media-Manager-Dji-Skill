# Analisar, executar e rever com contexto reduzido

Usar na preparação autorizada. São papéis separáveis, não três modelos obrigatórios.
O mesmo assistente pode executar as fases. A skill orienta o encaminhamento, mas não troca
por si o modelo da sessão; delegação depende das capacidades e autorização do ambiente.
Modelos, versões e esforços concretos pertencem ao perfil do caso/ambiente, não a este método.

## 0. Avaliar a dificuldade antes de planear

Após ler o brief e inspecionar a folha de contacto, abrir as fontes necessárias para a triagem.
O próprio responsável classifica cada grupo de vistas como **rotina** ou **escalar**, antes
de fechar enquadramentos ou exportar; não esperar que o utilizador encontre o problema.

Encaminhar para análise mais capaz se houver seleção ambígua entre fontes, dúvida sobre foco
ou oclusão num detalhe após inspeção, dificuldade em manter o assunto completo nos formatos,
conflito entre margens e composição, ou incerteza visual relevante sobre nivelamento/fidelidade.
Rotina exige fontes suficientemente inspecionadas e ausência desses sinais; desconhecimento
não conta como facilidade. A classificação pode mudar quando uma fonte/exportação revelar algo novo.

Registar só fase, classificação, motivo observável, IDs afetados e **modelo/versão + esforço**
recomendados pelo perfil. Distinguir a recomendação do modelo/esforço efetivamente usados;
se o ambiente não os expuser, declarar «não verificável». Não inferir esforço a partir do nome.
Escalar apenas os itens difíceis com fonte, dúvida e critérios, continuando o trabalho independente.

Ficheiro inacessível, hash divergente, ferramenta ausente ou falta de informação comercial são
pendências técnicas/factuais; aumentar o modelo não as resolve. Usar o procedimento aplicável.
Sem meio de executar a escalada, indicar modelo e esforço pretendidos e manter os itens dependentes
pendentes; não alegar que houve troca. A triagem não substitui a revisão de todas as exportações.

## 1. Decidir uma vez

O responsável pela análise lê o pedido e apenas os donos do caso aplicáveis. Inspeciona uma
folha de contacto para triagem e abre as fontes/candidatos necessários para decidir detalhes.
Regista fonte imediata orientada, assunto da vista, informação acrescentada, partes que devem
ficar inteiras, uso e enquadramento por formato. Uma aproximação moderada de uma figura inteira
pode acrescentar informação sem ser macro; experimentar antes de omitir todos os detalhes.

Para coordenadas: usar a fonte integral já orientada; origem no canto superior esquerdo,
`x1/y1` exclusivos. Converter posições de preview pela escala real; não tomar coordenadas
de ecrã como píxeis da fonte. Conferir a proporção por cálculo, não por aproximação textual.
Coordenadas estimadas continuam provisórias até rever a exportação. Não inventar rotação.

Congelar um **plano de execução temporário**, ligado ao catálogo existente, com:

- fontes: caminho/ID, hash, dimensões e versão imediata;
- vistas: ID/ordem, função, assunto, fonte, formatos e ações verificáveis;
- execução: editor permitido, operações autorizadas, destino e restrições relevantes;
- omissões/pendências e critérios visuais que o revisor deve conferir.

O plano não é aprovação humana nem um novo catálogo canónico. Reusar decisões enquanto fontes,
pedido e regras relevantes não mudarem; uma alteração invalida apenas os itens afetados.
Preencher hashes, caminhos e dimensões por leitura direta do inventário/ficheiros e serialização,
sem os retranscrever à mão na resposta do modelo. Se a conferência falhar, investigar a divergência;
não substituir o hash esperado automaticamente para aceitar uma fonte que possa ter mudado.

## 2. Executar sem voltar a selecionar

O executor recebe só o plano, fontes necessárias e instrução da ferramenta. Não precisa de
relê-los todos: manifesto, catálogo comercial, histórico e regras de marca já resolvidas pelo
planeador. O pacote tem de conter as restrições aplicáveis; se faltar editor/autorização,
fonte/versão ou uma decisão necessária, devolver essa lacuna ao planeador.

Executar as ações previstas em lote quando suportadas. Não trocar fontes, inventar cortes,
interpretar omissões como autorização para criar imagens nem aprovar a qualidade. Validar
geometria e entradas antes de exportar. Falha técnica devolve um erro concreto; não se resolve
relendo toda a marca ou aumentando o esforço do modelo.

Quando cortes locais estiverem autorizados e a entrada for PNG RGB orientado com cor conhecida,
usar `scripts/executar_cortes.py`; ler [contrato do executor](plano-de-cortes.md). Não escrever
um programa novo por sessão. Para Canva/outro editor obrigatório, o mesmo princípio aplica-se
às operações realmente disponíveis; o helper local não contorna essa restrição.

## 3. Verificar primeiro o que é mecânico

Conferir ficheiros efetivamente obtidos, contagem, dimensões, proporções, fontes/hashes,
ausência de ampliação e versão. Repetir o mesmo plano intacto deve reutilizar a entrega,
sem duplicar nem sobrescrever outro conteúdo. Correções fazem nova versão apenas dos itens
afetados e atualizam o pacote/catalogação correspondente.

Depois abrir **cada exportação**: geral com peça/base completas, detalhe com assunto intacto,
foco na dimensão de entrega, margens e continuidade da vista entre formatos. A folha de contacto
ajuda a comparar; não prova foco. Abrir imagens grandes separadamente evita falhas de transporte
de lotes. Registar evidência curta por exceção; sem inspeção, estado «não avaliado».

## 4. Escalar apenas o julgamento que falta

Um modelo de menor esforço pode coordenar trabalho fechado e fazer a primeira revisão visual
se demonstrar qualidade no material em causa. Reservar análise/revisão mais capaz para seleção
ambígua, detalhes difíceis, oclusões, conflito de composição entre formatos, referência de
nivelamento incerta, mudança de fonte/perfil ou discrepância não resolvida entre plano e imagem.
Não usar um modelo maior para repetir cálculos que a ferramenta verifica.

Uma correção com diagnóstico concreto pode ser revista pelo mesmo responsável. Se repetir o
mesmo defeito ou continuar sem evidência para decidir, parar a tentativa desse item e escalar
a exceção com fonte, plano e exportação; continuar os itens independentes. Esta passagem não
dispensa a revisão das restantes imagens nem constitui aprovação do utilizador.

Para escolher modelos, comparar primeiro entregas reais do caso, correções, omissões e tempo
observado. Contagem de ficheiros não mede qualidade; tamanho de contexto não mede tokens
faturados. Um ensaio pequeno não demonstra fiabilidade universal nem uma percentagem de poupança.
