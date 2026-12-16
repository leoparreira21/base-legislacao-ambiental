"""Roteiro metodológico de plano de manejo de RPPN aprovado pela Portaria IAT 371/2021."""

from lote_sema import sia

FONTE_RPPN = (
    'https://www.iat.pr.gov.br/sites/agua-terra/files/documento/'
    '2022-03/roteiro_metodologico_unico_plano_manejo_rppn.pdf'
)
FORMULARIO_RPPN = (
    'https://www.iat.pr.gov.br/sites/agua-terra/files/documento/'
    '2022-03/formulario_editavel_roteiro_unico_plano_manejo_rppn.docx'
)
PAGINA_RPPN = 'https://www.iat.pr.gov.br/Pagina/Reserva-Particular-do-Patrimonio-Natural-RPPN'
NOTA_RPPN = (
    'O Roteiro Metodológico Único está disponível na página de RPPNs do IAT, que identifica '
    'a revisão de 2021 e apresenta separadamente o formulário editável. O anexo de consulta '
    'traz excertos técnicos das páginas 9 a 34 e remete ao PDF integral para o conteúdo '
    'completo e os quadros. A designação Anexo 1 facilita a referência na base. O roteiro '
    'não tem numeração de anexo na publicação.'
)
TITULO = 'Roteiro Metodológico Único para Elaboração de Planos de Manejo de RPPNs'

EXCERTOS = """
Procedimentos de elaboração, homologação e revisão (p. 9–11)
3 PROCEDIMENTOS PARA ELABORAÇÃO DO PLANO DE MANEJO
3.1 CONCEITO DE PLANO DE MANEJO O Plano de manejo é um documento técnico mediante o qual, com base nos objetivos gerais de uma unidade de conservação, se estabelece seu Zoneamento e as normas que devem presidir o uso da área e o manejo dos recursos naturais, inclusive a implantação das estruturas físicas necessárias à sua gestão (Lei no 9.985/2000 - SNUC).
3.2 OBJETIVO DO PLANO DE MANEJO O principal objetivo do plano de manejo é servir de instrumento de gestão e apoio ao proprietário da RPPN. Portanto, sua elaboração contribui para que a RPPN cumpra com o objetivo previsto em sua criação, atendendo assim aos usos e as restrições previstas na legislação ambiental vigente.
3.3 ABRANGÊNCIA DO PLANO DE MANEJO O plano de manejo deverá abranger a área da RPPN declarada na sua portaria de criação, bem como algumas informações sobre sua área de influência.
3.4 ELABORAÇÃO DO PLANO DE MANEJO A elaboração do plano de manejo da RPPN é de responsabilidade do proprietário e deve ser conduzida por profissional habilitado, sendo necessário apresentar Anotações de Responsabilidade Técnica (ART) e deve seguir as seguintes etapas:
1ª etapa – O proprietário ou responsável pela RPPN deverá fazer contato com técnico no Escritório Regional do Instituto Água e Terra responsável, visando obter orientações para elaboração do Plano de Manejo da RPPN, conforme o Roteiro Metodológico próprio para as RPPN reconhecidas pelo órgão ambiental.
2ª etapa – O proprietário define a equipe que irá trabalhar na elaboração o Plano de Manejo, podendo a qualquer momento consultar o Técnico do Instituto Água e Terra para esclarecimento de dúvidas.
3ª etapa – Após elaboração do Plano de Manejo, o proprietário deverá protocolar no Escritório Regional do Instituto Água e Terra responsável pelo município em que se encontra localizada a RPPN.
4ª etapa – O proprietário faz contato com o Técnico responsável do Instituto Água e Terra, na região, com a finalidade de verificar se o protocolado está correto e colocarse à disposição para sanar quaisquer dúvidas durante o processo de análise do Plano de Manejo.
5ª etapa – De posse do protocolado o Técnico fará uma análise e apresentará suas considerações mediante manifestação técnica por escrito num prazo de 60 dias, indicando possíveis alterações, complementações, recomendações ou simplesmente dando um de acordo no documento. O Técnico, caso entenda necessário, poderá pedir o complemento diretamente ao proprietário e, depois de sanadas as pendências, enviará este procedimento à Diretoria do Patrimônio Natural (DIPAN) / Gerência de Biodiversidade (GEBD) / Divisão de Estratégias para Conservação (DEC).
6ª etapa – O processo é analisado pela DIPAN num prazo máximo de 60 dias, sempre a partir do recebimento via protocolo, podendo ter 3 (três) encaminhamentos:
a) Em caso de parecer positivo, o processo segue ao Gabinete da Presidência do Instituto Água e Terra para homologação via Portaria;
b) Em caso de parecer solicitando alterações, complementações ou recomendações retorna ao Regional do Instituto Água e Terra para comunicar o proprietário, e este terá 45 dias para readequar e reapresentar o Plano de Manejo para reanálise, podendo este prazo ser prolongado ou adiantado dependendo da situação e comunicação prévia do proprietário ao Técnico;
c) Em caso de parecer negativo, o processo retorna ao Regional para comunicar o proprietário via ofício, justificando os motivos do não aceite do Plano de Manejo. Observando que o proprietário poderá reunir-se com o Técnico, e solicitar por escrito, oportunidade para sanar as eventuais falhas, readequar completamente o Plano de Manejo e reapresentá-lo para nova análise. Observamos que, caso o proprietário não se manifeste no prazo estabelecido, o Instituto Água e Terra poderá, à sua vontade, arquivar o procedimento.
7ª etapa – Após publicada a Portaria, a mesma deverá ser entregue ao proprietário via ofício do Regional do Instituto Água e Terra, e o proprietário deverá providenciar o que segue:
a) 1 (uma) cópia do Plano de Manejo deverá ser mantida na Sede da RPPN;
b) 1 (uma) cópia do Plano de Manejo deverá ser destinada pelo proprietário à Biblioteca Municipal, devendo ser entregue via Prefeito Municipal;
c) Entregar ao Instituto Água e Terra a versão final do Plano de Manejo em meio digital (inclusive os mapas digitais e respectivos shapefiles de todos os estudos) para ser inserido no site do IAT e disponibilizado ao público.
3.5 REVISÃO DO PLANO DE MANEJO O plano de manejo da RPPN deverá ser revisado pelo proprietário e encaminhado ao IAT, seguindo as etapas do item “3.4 Elaboração do Plano de Manejo”. Nesta revisão poderão ser acrescentadas novas informações no diagnóstico adquiridas no decorrer do período e as atividades previstas nos programas de manejo. Caso ocorra alguma mudança nos objetivos específicos do plano, Zoneamento ou nas atividades previstas nos programas de manejo, que possam impactar de alguma forma a área da reserva, o proprietário deverá revisar o plano e encaminhar novamente para aprovação.

Estrutura, identificação e localização (p. 12–14)
4 ESTRUTURA DO PLANO DE MANEJO O plano de manejo da RPPN deverá ser apresentado seguindo a estrutura proposta no quadro abaixo:
1 ASPECTOS GERAIS
1.1 Capa e contracapa
1.2 Agradecimentos
1.3 Sumário
1.4 Lista de figuras, fotos, quadros, tabelas e mapas
1.5 Lista de abreviaturas e siglas
1.6 Introdução ou apresentação
2 FICHA E LOCALIZAÇÃO DA RPPN
2.1 Localização e acesso à RPPN
3 DIAGNÓSTICO 4 LEGISLAÇÃO 5 MAPEAMENTO
5.1 Mapas de caracterização de uso e cobertura da terra
5.2 Mapa de uso público (se houver visitação ou se houver intenção de abrir a Unidade para uso público)
5.3 Mapa de Zoneamento (obrigatório)
5.4 Mapa georreferenciado (obrigatório)
6 ZONEAMENTO
6.1 Zona de Proteção (obrigatória) 6.2 Zona de Administração (obrigatória, quando aplicável) 6.3 Zona de Uso Público (obrigatória, quando aplicável) 6.4 Zona de Restauração (obrigatória, quando aplicável) 6.5 Zona de Uso Conflitante (obrigatória, quando aplicável)
7 DIRETRIZES PARA PROGRAMAS DE MANEJO E PROJETOS ESPECÍFICOS
7.1 Programa de Proteção, Fiscalização e Monitoramento (obrigatório) 7.2. Programa de Administração (obrigatório, quando aplicável) 7.3. Programa de Uso Público (obrigatório, quando aplicável) 7.4. Programa de Pesquisa (opcional) 7.5. Programa de Restauração (obrigatório, quando aplicável)
REFERÊNCIAS ANEXOS
5 ORIENTAÇÕES PARA A ELABORAÇÃO DO PLANO DE MANEJO
5.1 ASPECTOS GERAIS Os itens iniciais a serem inseridos no plano de manejo são aqueles que introduzem e apresentam o documento e estão descritos a seguir:
Capa (obrigatório): deve constar o nome da RPPN, número de volumes (quando houver mais de um), instituição onde será apresentado, ano de entrega.
Folha de rosto (obrigatório): indicar a equipe técnica por área temática.
Agradecimentos (opcional): àqueles que contribuíram de maneira relevante com a elaboração do Plano de Manejo, incluindo instituições de fomento.
Sumário (obrigatório): consiste na enumeração das principais divisões, seções e outras partes do trabalho, na mesma sequência em que aparecem no documento.
Lista de figuras, fotos, quadros, tabelas e mapas (obrigatório): deve apresentar na mesma ordem em que aparece no texto. Recomenda-se uma lista para cada tipo de ilustração. Ex.: figuras, fotos, quadros, gráficos, mapas, etc.
Lista de abreviaturas e siglas (obrigatório): relação em ordem alfabética, seguida das palavras ou expressões correspondentes grafadas por extenso.
Introdução ou apresentação: descrever de maneira sucinta as informações gerais da propriedade, como município de localização, área total e classificação fitogeográfica. Relatar o histórico e motivação de criação da RPPN e do nome dado à área e apresentar a estrutura do documento. Trata-se apenas da exposição do documento e dos dados que virão a seguir, referentes à RPPN, não devendo exceder uma página.
5.2 FICHA E LOCALIZAÇÃO DA RPPN A ficha sintetiza as principais informações de localização da RPPN, esta deve ser sucinta e apresentada conforme o quadro a seguir
Abaixo da ficha resumo deve ser inseridos os seguintes mapas de localização e acesso à RPPN:
• Mapa de localização e situação da RPPN: identificar a localização da UC em relação ao país, estado e município e apresentar a situação da RPPN através do limite da mesma, sobreposto a uma imagem de satélite atual.
• Acesso à RPPN: apresentar e identificar as principais vias de acesso à RPPN.

Diagnóstico e legislação (p. 14–22)
5.3 DIAGNÓSTICO O diagnóstico proposto para o presente modelo deve apresentar informações das condições e características da RPPN de forma direta e que sejam indispensáveis para subsidiar o seu planejamento e manejo. Para tanto, foi adotado o modelo de Quadros Síntese para agrupar os componentes biótico, abiótico e antrópico, sempre de maneira sucinta e objetiva, devendo ser consideradas as informações locais. O objetivo é que o diagnóstico contenha dados suficientes para a definição do Zoneamento e elaboração dos programas de manejo, com a apresentação das informações de forma objetiva nos quadros síntese, abordando os principais pontos de forma inteligível para os gestores da RPPN. O indicado é que sejam utilizados prioritariamente dados primários e, caso sejam utilizados dados secundários, estes devem estar atualizados e ser provenientes de fontes confiáveis. Em ambos os casos, é passível a solicitação de complementações pelo órgão responsável, caso os dados apresentados não sejam suficientes ao adequado planejamento e gestão da RPPN. Dados primários, para os fins do presente roteiro, são aqueles coletados in loco e com o emprego de metodologias consagradas, enquanto os dados secundários são obtidos através de levantamento bibliográfico, podendo ou não ser complementados por observações de campo. A caracterização da flora da RPPN (estágios sucessionais, estratificação e principais espécies que caracterizam este ambiente) deve ser realizada através de levantamento de dados primários, pois esta norteará o Zoneamento da UC. Nesse sentido, a elaboração de Levantamento Florístico acompanhado da respectiva Anotação de Responsabilidade Técnica (ART) é requisito mínimo para o Plano de Manejo das RPPN estaduais. Quando for possível, utilizar dados primários também para os levantamentos de fauna, do meio abiótico e do meio antrópico ou priorizar o levantamento em trabalhos posteriores, sobretudo em pesquisas científicas. A inserção de fotos relevantes e pertinentes à caracterização dos meios abiótico, biótico e antrópico deverá ser feita em seguida aos Quadros Síntese. É obrigatória a inserção de fotos da RPPN após cada Quadro Síntese, de forma que as mesmas retratem as características identificadas no diagnóstico da reserva.
5.4 LEGISLAÇÃO Relacionar a legislação relativa aos três âmbitos governamentais (federal, estadual e municipal), pertinentes e aplicáveis à RPPN e que possam ter desdobramentos para esta. Trata-se de um levantamento sucinto, onde as informações são colocadas em quadro simples. Seguir o modelo de preenchimento do quadro abaixo:

Mapeamento (p. 22–24)
5.5 MAPEAMENTO Este item é direcionado para a espacialização das informações apresentadas na etapa de Diagnóstico da RPPN e deve caracterizar espacialmente os ambientes abiótico, biótico e antrópico que compõem a UC. Os mapas a serem apresentados estão relacionados abaixo.
5.5.1 Mapas de caracterização de uso e cobertura da terra
• Hipsometria e declividade: representar o relevo e suas diferenças de elevação e declividade utilizando como base cartográfica o mapeamento na escala 1:50.000 do estado do Paraná, disponível na página do Instituto Água e Terra, ou fonte mais detalhada quando houver;
• Hidrografia: espacializar e representar os recursos hídricos encontrados na RPPN, como rios, nascentes, cachoeiras, áreas úmidas, dentre outras feições hídricas;
• Cobertura vegetal: realizar o mapeamento de acordo com as fitofisionomias, tipologias e estágios sucessionais identificados no levantamento arbóreo da RPPN;
• Uso da terra existente na RPPN: identificar no mapa as infraestruturas existentes, estradas ou trilhas recreativas ou de fiscalização, pontos de atrativos, dentre outros. A base do mapa deve ser o layer da cobertura vegetal;
• Área de influência da RPPN: utilizar imagem de satélite como base do mapa para representar a área de influência definida no quadro síntese do meio antrópico. Identificar no mapa as ameaças e impactos citados na caracterização da Unidade.
5.5.2. Mapa de uso público (se houver visitação ou se houver intenção de abrir a Unidade para uso público) Demonstrar as estruturas existentes e propostas para a RPPN, como trilhas existentes, trilhas a serem abertas ou desativadas, localização do centro de visitantes, localização de pontes, passarelas e portões, dentre outras, além da localização dos atrativos.
5.5.3 Mapa de Zoneamento (obrigatório) Neste item deverá ser apresentado o mapa de Zoneamento, de maneira que as zonas sejam delimitadas a partir do cruzamento das informações levantadas no diagnóstico e ilustre os tipos de usos e normas permitidos nas zonas para que os objetivos da unidade sejam alcançados de forma harmônica e eficaz.
5.5.4 Mapa georreferenciado (obrigatório) O georreferenciamento1 da RPPN deverá seguir os níveis de precisão cartográfica 2 definidos na seguinte legislação: Lei Federal nº 10.267, de 28 de agosto de 2001, Decreto nº 4.449, de 30 de outubro de 2002, e Manual de Norma Técnica para Georreferenciamento de Imóveis Rurais 3ª edição, ou norma mais atual caso houver, porém sem a necessidade de certificação no INCRA e assinatura de confrontantes. Neste item deverá ser apresentado o mapa do georreferenciamento do limite da RPPN contendo área, legenda, grade de coordenadas, escala numérica e escala gráfica, data, responsável técnico, dentre outros atributos cartográficos necessários. Nos Anexos deverão ser apresentados:
• Mapa digital: mapa em formato .pdf do georreferenciamento do limite da RPPN contendo área, legenda, escala numérica e gráfica, grade de coordenadas, data, responsável técnico, dentre outros atributos cartográficos necessários;
• Arquivo digital do polígono que delimita a RPPN em formato vetorial (shapefile), contendo no mínimo as seguintes extensões: .shp, .shx, .dbf, .prj, no Datum SIRGAS 2000 e no sistema de projeção UTM - Universal Transversa de Mercator (EPSG: 31981, zona 21 ou EPSG:31982, zona 22) ou em Coordenadas Geográficas (EPSG: 4674). É necessário que o arquivo contenha pelo menos os seguintes atributos na tabela:
a) Nome completo;
b) Data de criação;
c) Município;
d) Proprietário;
e) Área em hectare.
• Memorial descritivo de todas as coordenadas definidoras dos limites da RPPN e, se houver, relatório de cálculo;
• ART do (a) Responsável Técnico (a) pelo georreferenciamento.

Zoneamento (p. 24–28)
5.6 ZONEAMENTO Zoneamento é a definição de setores ou zonas em uma unidade de conservação com objetivos de manejo e normas específicas, com o propósito de proporcionar os meios e as condições para que todos os objetivos da unidade possam ser alcançados de forma harmônica e eficaz (SNUC, 2000). Sendo uma ferramenta de planejamento espacial; que tem como objetivo estabelecer usos diferenciados para cada espaço, segundo o grau de conservação da vegetação, objetivos de manejo da área, potencialidades e características locais, para ser estabelecido; necessita da integração dos levantamentos temáticos, gerando assim a delimitação espacial de cada área da RPPN de acordo com a sua aptidão. As zonas propostas neste roteiro são: Zona de Proteção, Zona de Administração, Zona de Uso Público, Zona de Restauração e Zona de Uso Conflitante. Além destas, outras zonas poderão ser acrescentadas visando atender aos objetivos da RPPN. Sempre que possível, deve-se adotar alternativas e tecnologias de baixo impacto ambiental para realização das ações voltadas às zonas propostas, não sendo permitida a circulação de animais domésticos no interior da RPPN, assim como a deposição de resíduos de qualquer natureza.
5.6.1 Zona de Proteção (obrigatória) É uma zona obrigatória e deve abranger a maior parte da RPPN. Caracteriza-se por apresentar menor grau de alteração e abrigar os atributos destinados à conservação do patrimônio natural e cultural. Nessa zona devem estar presentes amostras mais significativas, espécies raras, endêmicas, ameaçadas de extinção.
Na Zona de Proteção são permitidos somente usos voltados às ações de conservação, pesquisa científica, monitoramento, proteção e fiscalização. Sendo permitida a instalação de infraestrutura, desde que estritamente voltadas às que contribuem com os usos permitidos nesta zona. O objetivo geral do manejo desta zona é a preservação do ambiente natural e ao mesmo tempo facilitar as atividades de pesquisa científica e educação ambiental.
5.6.2 Zona de Administração (obrigatória, quando aplicável)
São áreas destinadas a englobar a infraestrutura administrativa da RPPN, abrangendo habitações, oficinas e outros. Estas áreas devem ser escolhidas e controladas de forma a não conflitar com seu caráter natural. Esta zona não é obrigatória, porém é recomendável a destinação de local para instalação de infraestrutura administrativa no futuro. Deve estar localizada, sempre que possível, nas bordas da UC ou em áreas que já foram alteradas. O objetivo geral de manejo é minimizar o impacto da implantação das estruturas ou os efeitos das obras no ambiente natural ou cultural da UC.
5.6.3 Zona de Uso Público (obrigatória, quando aplicável)
São áreas naturais ou com pequena alteração antrópica, com atrativos naturais ou culturais relevantes, que despertam o interesse dos visitantes para atividades de uso público em contato com a natureza. O ambiente é mantido o mais próximo possível do natural, podendo conter Centro de Visitantes, museus, outras facilidades e serviços. A Zona de Uso Público somente constará no PM caso a RPPN execute ações de uso público ou haja potencial e interesse do proprietário em realizar atividades de visitação, recreação ou educação ambiental na unidade no futuro. É necessário que existam ações de fiscalização e monitoramento das atividades de uso público, de forma sistemática e intensiva visando garantir a adequabilidade e a sustentabilidade ambiental. É vedado o uso de fogo (fogueiras, churrascos) no interior da RPPN para fins de uso público. O objetivo geral de manejo é o de facilitar a recreação e a educação ambiental em harmonia com o meio.
5.6.4 Zona de Restauração (obrigatória, quando aplicável) A restauração ecológica refere-se aos conjuntos de ações que objetivam o desenvolvimento ou a estabilização de ecossistemas nativos em áreas onde estes foram removidos ou degradados, visando ao retorno das características primárias da biodiversidade tanto quanto possível. As Zonas de Restauração são áreas com significativo grau de alteração nas quais devem ser empregados métodos ativos (plantio de mudas, semeadura direta, nucleação, transposição de solo, enriquecimento, etc.) ou passivos (proteção da área para possibilitar a regeneração natural) de restauração ecológica. A Zona de Restauração é de caráter ocasional e temporário, por isso poderá conter construções de apoio aos procedimentos de restauração, porém, após comprovada a restauração a zona deverá ser incorporada à Zona de Proteção ou às outras zonas pertinentes. Nas ações voltadas à restauração de áreas degradadas, somente poderão ser utilizadas espécies nativas ou aquelas facilitadoras da recuperação. Se necessário deverão existir ações voltadas à erradicação das espécies exóticas ou invasoras, sendo permitida a visitação de baixo impacto, desde que não se trate de manchas de restauração em meio a uma matriz de zona silvestre e que as atividades não comprometam sua restauração. Devem ser realizadas atividades de fiscalização, proteção e de monitoramento das áreas de restauração. O objetivo geral de manejo é deter a degradação dos recursos ou restaurar a área.
5.6.5 Zona de Uso Conflitante (obrigatória, quando aplicável) Esta zona compreende áreas de interesse social e de utilidade pública como estradas, ferrovias, faixas de domínio de redes de alta tensão, servidões de passagem, entre outras que não são compatíveis com os objetivos de manejo da UC, mas que devem ser especializadas caso incidam na RPPN. O objetivo do manejo é contemporizar a situação existente, estabelecendo procedimentos que minimizem os impactos sobre a UC.

Programas de manejo e projetos específicos (p. 28–33)
5.7 DIRETRIZES PARA PROGRAMAS DE MANEJO E PROJETOS ESPECÍFICOS Os Programas de Manejo contêm o detalhamento das ações e atividades que são executadas ou previstas para a correta gestão da área. São agrupados por áreas temáticas e estão vinculados ao objetivo de manejo e Zoneamento da RPPN.
Cada programa deverá conter o título (nome do programa), apresentação dos objetivos do programa e ações a serem alcançadas, resultados esperados com fontes de verificação, em formato de quadro síntese contendo atividades e cronograma de execução, necessidade ou não de um projeto específico (sim ou não), e fonte do recurso (próprio ou parceria), como os exemplos apresentados ao longo deste item. Portanto, cada programa conta com atividades a serem executadas, com prazos estipulados, possíveis fontes de recurso e, dependendo do caso, com a indicação de necessidade de projetos específicos, que somente serão necessários caso seja preciso detalhar alguma ação/atividade que envolva conhecimento específico. As atividades propostas pelos programas poderão se relacionar com um ou vários programas de manejo e abranger uma ou várias zonas. Os custos estimados para cada atividade não precisam constar nesse momento, mas devem ser detalhados nos projetos específicos quando estes forem previstos. Os projetos específicos podem ser realizados caso haja necessidade de detalhar atividades que envolvam conhecimento específico, uma vez que, detalham as ações a serem realizadas buscando executar as atividades propostas nos programas, de maneira a garantir a efetividade desses. Os projetos específicos podem ser apresentados no momento da entrega do PM ou posteriormente e devem ser encaminhados para ciência e/ou aprovação do IAT, conforme o caso. Não há um modelo padrão a ser seguido, pois de acordo com a atividade, os projetos devem ser mais ou menos detalhados. No entanto, recomenda-se que os projetos contenham dados referentes ao público-alvo, metodologia a ser empregada, cronograma de execução, profissionais envolvidos, custos, parcerias, entre outros, tendo como objetivo demonstrar as variantes necessárias para execução de uma dada atividade. Para facilitar o entendimento, os temas foram divididos em cinco programas: 1) Programa de Proteção, Fiscalização e Monitoramento; 2) Programa de Administração; 3) Programa de Uso Público; 4) Programa de Pesquisa e 5) Programa de Restauração. Caso seja necessário, poderão ser acrescentados outros programas de manejo visando atender ao(s) objetivo(s) da RPPN.
5.7.1 Programa de Proteção, Fiscalização e Monitoramento (obrigatório) Este programa abrange atividades de proteção e fiscalização visando minimizar os impactos negativos que podem afetar a RPPN. Nesse Programa estão incluídas as atividades de restauração de áreas degradadas, controle e erradicação de espécies exóticas, sinalização, segurança e manutenção de estruturas de apoio. Já as atividades de monitoramento são aquelas que buscam acompanhar a efetividade das ações realizadas e prevenir novos impactos sobre a RPPN. Uma maneira de efetivar o monitoramento é a definição e acompanhamento de indicadores que demonstrem o alcance e manutenção dos objetivos e estratégias de manejo propostas para a RPPN.
5.7.2. Programa de Administração (obrigatório, quando aplicável) Este Programa se refere à gestão da RPPN em relação aos temas administração, comunicação e sustentabilidade econômica da Reserva. O principal foco deste programa é indicar quais as ações administrativas que devem ser realizadas para se proceder à correta gestão da RPPN, como processos administrativos, operacionalização de processos para implantação de infraestruturas (projetos e orçamentos), gestão financeira, gestão de pessoas, dentre outros. É foco deste Programa também a busca das melhores alternativas para captação de recursos financeiros que possam ser investidos na RPPN.
Deve ser avaliada a sustentabilidade financeira da RPPN, ou seja, as fontes atuais e potenciais de recursos para sua gestão. Com base nessa análise, deverão ser definidos objetivos e metas para a formação de parcerias e para o desenvolvimento de negócios sustentáveis na RPPN. Alguns modelos de apoio que podem ser abordados para as RPPN são: Pagamentos por Serviços Ambientais (PSA), cobrança de ingresso para visitação, ações remuneradas de educação ambiental, projetos para compensação ambiental de empreendimentos (para licenciamento, certificação e outros), projetos para programas de conversão de multas ambientais, apoio do setor privado (para marketing ecológico ou por afinidade com a conservação da natureza), entre outras possibilidades.
5.7.3. Programa de Uso Público (obrigatório, quando aplicável) O Programa de Uso Público engloba as questões de educação e interpretação ambiental e atividades de ecoturismo direcionadas aos visitantes, além de capacitação (cursos e treinamentos relacionados à temática ambiental nas dependências da RPPN). A apresentação das atividades de uso público descritas no referido programa somente será necessária se forem desenvolvidas ou se houver a pretensão futura de implementar atividades de uso público na RPPN, tais como a condução de grupos para visitação aos atrativos (trilhas, mirantes, cachoeiras, cavernas, observação de aves, entre outros).
5.7.4 Programa de Pesquisa (opcional) Este programa trata das pesquisas a serem realizadas na área da RPPN. Por meio das pesquisas o proprietário conhecerá melhor a área, buscando aprimorar as informações do Plano de Manejo. O Programa de Pesquisa pode ser desenvolvido em parceria com instituições de ensino local e/ou regional, oportunizando um campo de pesquisa para estudantes de cursos correlatos à conservação da natureza, além de promover a divulgação da UC. Não é um programa obrigatório, porém, recomenda-se que o conhecimento sobre a RPPN seja sempre aprimorado, com vistas a aperfeiçoar o PM, desta maneira, cada pesquisa deve ter elaborado um projeto específico voltado ao objetivo da pesquisa a ser realizada e, após concluídas, as pesquisas obrigatoriamente devem ser incluídas como apêndice do PM e enviadas ao IAT, para complementação do PM existente.
5.7.5 Programa de Restauração (obrigatório, quando aplicável). O Programa de Restauração trata de ações que serão realizadas na RPPN em áreas que necessitam ser recompostas. A finalidade desse programa é restabelecer o equilíbrio ecológico por meio de metodologias ativas ou passivas de restauração, sendo vedada a utilização de espécies exóticas. A implementação dos projetos de restauração poderá ser por meio de parcerias com instituições públicas, privadas, organização não governamental ou ainda pelo proprietário por meio de recursos próprios ou por captação de recursos financeiros.

Referências e anexos do plano (p. 34)
5.8 REFERÊNCIAS De caráter obrigatório, diz respeito ao conjunto padronizado de informações retiradas do material informacional consultado. É obrigatória a apresentação das referências conforme as normas da Associação Brasileira de Normas Técnicas (ABNT).
5.9 ANEXOS Apresentar os anexos relevantes e pertinentes ao Plano de Manejo, referentes ao que foi solicitado neste oteiro, como por exemplo: a) Lista de espécies de flora; b) Lista de espécies de fauna; c) Anotação de Responsabilidade Técnica (ART) (assinada), ou documento similar, do responsável técnico pela elaboração do Plano e demais integrantes da equipe, além de outros aspectos relevantes; d) Documentos relevantes que possam auxiliar na complementação das informações apresentadas no Plano de Manejo.

"""

MODELOS = (
    ('Ficha resumo da RPPN', '13–14'),
    ('Quadros de diagnóstico dos meios abiótico, biótico e antrópico, gestão e integração dos dados', '15–21'),
    ('Quadro síntese da legislação', '21–22'),
    ('Quadros de descrição e normas de cada zona', '25–28'),
    ('Quadros síntese dos programas de manejo', '30–33'),
    ('Exemplo de lista de espécies da flora', '34'),
)

SINTESE = """
- **Elaboração e revisão.** O proprietário contrata profissional habilitado e apresenta ART. O roteiro descreve contato e protocolo no Escritório Regional, análise regional e análise pela Diretoria do Patrimônio Natural. Prevê 60 dias para cada análise e 45 dias para readequação quando solicitada, nas condições da etapa 6. Depois da homologação, prevê cópias na sede e na biblioteca municipal e entrega digital ao IAT. Mudanças com impacto na reserva demandam reapresentação. [Roteiro oficial, p. 9–11]({fonte}#page=9).
- **Estrutura e diagnóstico.** Preparar identificação da reserva, do proprietário e do imóvel, apresentação, localização e acesso, diagnóstico e legislação aplicável. O diagnóstico usa quadros para os componentes abiótico, biótico e antrópico, gestão e integração dos dados. As fotos que mostram as características descritas são obrigatórias. [Roteiro oficial, p. 12–22]({fonte}#page=12).
- **Mapas e zoneamento.** Incluir mapas de uso e cobertura da terra, zoneamento e georreferenciamento, além de mapa de uso público quando aplicável. O roteiro pede mapa em PDF, vetor shapefile no sistema de referência especificado, memorial e ART. A Zona de Proteção é obrigatória e ocupa a maior parte da reserva. As zonas de administração, uso público, restauração e uso conflitante são definidas conforme a ocorrência. [Roteiro oficial, p. 22–28]({fonte}#page=22).
- **Programas e complementos.** São obrigatórios proteção, fiscalização e monitoramento. Administração, uso público e restauração são obrigatórios quando aplicáveis, e pesquisa é opcional. Cada programa organiza objetivos, ações, prazos, resultados e fontes de verificação. Relacionar projetos específicos quando necessários e incluir referências segundo a ABNT e anexos pertinentes. [Roteiro oficial, p. 28–34]({fonte}#page=28).
"""


def anexo_rppn(item, linhas):
    """Retorna a seção da norma mãe e o documento de diretrizes da RPPN."""
    assert item['arquivo'] == 'portaria-iat-371-2021'
    assert any('Instituir o Roteiro Metodológico único' in l for l in linhas)

    slug = f'{item["arquivo"]}-anexo1'
    secao = f'### ANEXO 1 — {TITULO} {{#anexo1}}\n\n[[{slug}|Texto e síntese]]\n\n'
    blocos = []
    indice = 0
    for bloco in EXCERTOS.strip().split('\n\n'):
        titulo, *linhas = bloco.splitlines()
        blocos.append(f'### {titulo}\n')
        for linha in linhas:
            indice += 1
            blocos.append(f'- **Linha {indice}** {{#anexo1_lin{indice}}} {linha}')
        blocos.append('')
    modelos = '\n'.join(
        f'- {nome} ([p. {paginas}]({FONTE_RPPN}#page={paginas.split("–")[0]})).'
        for nome, paginas in MODELOS
    )
    texto = (
        f'---\nanexo: ANEXO 1\nnorma_mae: "[[{item["arquivo"]}]]"\narquivo: {slug}\n'
        'tipo_anexo: diretriz-estudo\n'
        f'estudo: {sia.yq(TITULO)}\n'
        'atividades: [rppn, plano-manejo]\nmodalidades: []\n'
        'tags: [estudo-ambiental, plano-manejo, rppn, unidade-conservacao]\n'
        f'fonte: {sia.yq(FONTE_RPPN)}\n---\n\n'
        f'# {TITULO}\n\n## Texto do anexo\n\n'
        'Excertos técnicos das seções 3 a 5. O PDF oficial reúne o contexto, os quadros e as referências completas. '
        f'[Roteiro integral do IAT]({FONTE_RPPN}).\n\n'
        + '\n'.join(blocos)
        + '\n### Modelos e exemplos do IAT\n\n'
        + modelos
        + f'\n\n[Formulário oficial editável]({FORMULARIO_RPPN}) e [página do IAT sobre RPPNs]({PAGINA_RPPN}).\n\n'
        + '## Síntese do conversor (não é texto normativo)\n'
        + SINTESE.format(fonte=FONTE_RPPN)
    )
    return secao, {slug: texto}
