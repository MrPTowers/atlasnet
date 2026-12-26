"""Every text of ATLAS - Borikén that isn't a number, in Spanish and English -> boriken/data/texts.json (`python3 -m pipelines.boriken.texts`; `--check`
looks for every quoted passage on its page). SRC = key: (link, name, exact passage). In a text, {key} becomes a numbered [n] marker. Facts sit in STATUS,
EXPLAIN, NOTES and POWER; CMT is the labelled opinion layer (positions: DECISIONS.md and pipelines/commentary/POSITIONS.md)."""
import html
import json
import re
import subprocess
import sys
import time
import unicodedata

from pipelines.boriken import econ_texts as ET
from pipelines.boriken import land_texts as LT
from pipelines.boriken import work_texts as WT

W, WE = 'https://en.wikipedia.org/wiki/', 'https://es.wikipedia.org/wiki/'
LAW, MET = 'https://www.law.cornell.edu/uscode/text/48/', 'https://www.metro.pr/noticias/'
EPR, CEE = 'https://electionspuertorico.org/', 'https://elecciones2024.ceepur.org/Escrutinio_General_123/data/'
MIA = 'https://www.marxists.org/archive/'
CRS = 'https://www.everycrsreport.com/files/2026-10-27_IN12598_18ed7b1bf43fe0229680d43bf5a9152305bd2313.html'
SRC = {
    'w67': (W + '1967_Puerto_Rican_status_referendum', 'Wikipedia: 1967', 'The major pro-statehood party, the Partido Estadista Republicano , boycotted the referendum.'),
    'w98': (W + '1998_Puerto_Rican_status_referendum', 'Wikipedia: 1998', 'commonwealth advocates, among others, urged voters to vote for "none of the above"'),
    'w98c': (W + '1998_Puerto_Rican_status_referendum', 'Wikipedia: 1998', 'in the absence of constitutionally valid status options and definitions acceptable to Congress, the debate over status yields few or no conclusive results'),
    'w12': (W + '2012_Puerto_Rican_status_referendum', 'Wikipedia: 2012', 'leaving the second question blank as a protest to what they said was "an anti-democratic process" and "a trap"'),
    'w12c': (W + '2012_Puerto_Rican_status_referendum', 'Wikipedia: 2012', 'it provided Congress an opportunity to ignore the vote, which it did'),
    'w17': (W + '2017_Puerto_Rican_status_referendum', 'Wikipedia: 2017', 'This figure is attributed to a boycott led by the pro-status quo PPD party'),
    'w17b': (W + '2017_Puerto_Rican_status_referendum', 'Wikipedia: 2017', 'a letter from the Trump administration recommended to add the Commonwealth, the current status, in the plebiscite'),
    'w20': (W + '2020_Puerto_Rican_status_referendum', 'Wikipedia: 2020', 'The Referendum was announced by Puerto Rico Governor Wanda Vázquez Garced on May 16, 2020.'),
    'w20j': (W + '2020_Puerto_Rican_status_referendum', 'Wikipedia: 2020', 'The referendum was not approved by the US Department of Justice under the Trump administration'),
    'w20n': (W + '2020_Puerto_Rican_status_referendum', 'Wikipedia: 2020', 'The referendum was non-binding, as the power to grant statehood lies with the US Congress'),
    'w24': (W + '2024_Puerto_Rican_status_referendum', 'Wikipedia: 2024', 'to denounce the referendum and call for either a boycott or for voters to spoil their ballots'),
    'w24c': (W + '2024_Puerto_Rican_status_referendum', 'Wikipedia: 2024', 'In 2022, the United States House of Representatives passed the Puerto Rico Status Act. It did not pass the United States Senate.'),
    'e24': (WE + 'Plebiscito_sobre_el_estatus_pol%C3%ADtico_de_Puerto_Rico_de_2024', 'Wikipedia (es): 2024', 'la consulta no será vinculante ni para el Gobierno puertorriqueño ni para el Congreso de los Estados Unidos'),
    'el24': (WE + 'Elecciones_generales_de_Puerto_Rico_de_2024', 'Wikipedia (es): elecciones 2024', 'había eliminado las candidaturas coaligadas que existían en la ley para facilitar las alianzas'),
    'el24v': (WE + 'Elecciones_generales_de_Puerto_Rico_de_2024', 'Wikipedia (es): elecciones 2024', 'el éxito de la Alianza depende del mecanismo de "voto mixto"'),
    'mvc26': (MET + '2026/12/14/victoria-ciudadana-apuesta-por-la-alianza/', 'Metro, 14-12-2026', 'promover una nueva alianza con el Partido Independentista Puertorriqueño (PIP) y otras fuerzas políticas del país bajo una sola columna electoral'),
    'bern': ('https://internationalviewpoint.org/A-New-Alliance-Could-Change-Puerto-Rican-Politics', 'Rafael Bernabe, International Viewpoint, 2024', 'I would say neither party is a socialist party.'),
    'duo': ('https://internationalviewpoint.org/A-New-Alliance-Could-Change-Puerto-Rican-Politics', 'Ed Morales, International Viewpoint, 2024', 'a series of uprisings by nationalist forces have been met with repression by US agencies'),
    'prog': ('https://www.metro.pr/noticias/2024/09/18/alianza-pip-mvc-presenta-su-futuro-programa-de-gobierno', 'Metro, 18-9-2024', 'Convocarán una Asamblea Constitucional de Estatus como mecanismo procesal para que el pueblo ejerza su derecho a la libre determinación'),
    'bern23': ('https://www.metro.pr/noticias/2023/12/19/bernabe-rechaza-calificacion-de-la-alianza-pip-mvc-como-independentista-socialista-o-comunista/', 'Metro, 19-12-2023', 'el hecho de que haya independentistas no quiere decir que la alianza sea independentista'),
    'rumbo': ('https://marxismo.mx/19659-2', 'Rumbo Alterno, ICR Puerto Rico (2024)', 'el rompimiento que nos ofrece es importante y necesario pero no es suficiente'),
    'cam': ('https://truthout.org/articles/a-people-s-recovery-radical-organizing-in-post-maria-puerto-rico', 'Juan Carlos Dávila, Truthout (2017)', 'The CAMs fight hunger while striving to raise the political consciousness of participants.'),
    'gag': (W + 'Gag_Law_(Puerto_Rico)', 'Wikipedia: Gag Law', 'It was passed by a legislature that was overwhelmingly dominated by members of the Popular Democratic Party (PPD)'),
    'ppd52': (W + 'Popular_Democratic_Party_(Puerto_Rico)', 'Wikipedia: PPD', 'In 1952 he assumed the responsibility of pushing forward the drafting of a constitution to create the Commonwealth of Puerto Rico'),
    'can': (W + 'Can%C3%B3vanas,_Puerto_Rico', 'Wikipedia: Canóvanas', 'Canóvanas was a barrio (district) of the municipality of Loíza for over 400 years.'),
    'cane': (WE + 'Can%C3%B3vanas', 'Wikipedia (es): Canóvanas', 'Fundado en 1970'),
    'flo': (WE + 'Florida_(Puerto_Rico)', 'Wikipedia (es): Florida', 'Fue fundado el 14 de junio de 1971.'),
    'mino': (WE + 'C%C3%A1mara_de_Representantes_de_Puerto_Rico', 'Wikipedia (es): Cámara', 'garantiza la representación de las minorías'),
    'fam': ('https://www.elnuevodia.com/noticias/gobierno/notas/diez-anos-despues-los-municipios-siguen-pagando-el-costo-de-promesa/', 'El Nuevo Día, 28-6-2026', 'incluyó, en el primer plan fiscal certificado por la JSF, la eliminación del Fondo de Equiparación'),
    'muni': (W + 'Municipalities_of_Puerto_Rico', 'Wikipedia: municipios', 'the municipalities are governed by a popularly elected strong mayor and unicameral legislature'),
    'terr': (W + 'Territorial_Clause', 'Wikipedia: Territorial Clause', 'grants Congress the constitutional authority for the management and control of all territories'),
    'const': (W + 'Constitution_of_Puerto_Rico', 'Wikipedia: Constitution of Puerto Rico', 'ratified by the U.S. Congress as per Pub. L. 82–447 on July 3, 1952'),
    'c11': (W + 'Political_status_of_Puerto_Rico', 'Wikipedia: Political status', 'Congress may unilaterally repeal the Puerto Rican Constitution'),
    'pres': (W + 'Politics_of_Puerto_Rico', 'Wikipedia: Politics of Puerto Rico', 'its residents cannot vote in the U.S. presidential elections'),
    'rc': (W + 'Resident_Commissioner_of_Puerto_Rico', 'Wikipedia: Resident Commissioner', 'but they cannot vote on the final disposition of legislation on the House floor'),
    'rcn': (W + 'Resident_Commissioner_of_Puerto_Rico', 'Wikipedia: Resident Commissioner', 'Pablo José Hernández Rivera since January 3, 2025'),
    'p2121': (LAW + '2121', '48 U.S.C. § 2121', 'The Oversight Board shall consist of seven members appointed by the President'),
    'p2121g': (LAW + '2121', '48 U.S.C. § 2121', 'shall be an ex officio member of the Oversight Board without voting rights'),
    'p2127': (LAW + '2127', '48 U.S.C. § 2127', 'the territorial government shall designate a dedicated funding source, not subject to subsequent legislative appropriations'),
    'p2128': (LAW + '2128', '48 U.S.C. § 2128', 'exercise any control, supervision, oversight, or review over the Oversight Board or its activities'),
    'p2142': (LAW + '2142', '48 U.S.C. § 2142', 'the Oversight Board shall determine in its sole discretion whether each proposed Budget is compliant with the applicable Fiscal Plan'),
    'p2144': (LAW + '2144', '48 U.S.C. § 2144', 'including preventing the enforcement or application of the law'),
    'p2149': (LAW + '2149', '48 U.S.C. § 2149', 'An Oversight Board shall terminate upon certification by the Oversight Board that'),
    'cost': ('https://docs.pr.gov/files/OGP/Website_OGP/Comunicaciones/FINANCIAL-OVERSIGHT-AND-MANAGEMENT-BOARD-FOR-PR.pdf', {'es': 'Oficina de Gerencia y Presupuesto: costo de PROMESA (PDF)', 'en': 'Office of Management and Budget: cost of PROMESA (PDF)'}, '$1.98B Total PROMESA'),
    'crs': (CRS, 'Congressional Research Service', 'sent dismiss al notices to five of the seven members'),
    'crsn': (CRS, 'Congressional Research Service', 'Nixon is the sole member of the Oversight Board who did not receive a dismissal notice.'),
    'inj': ('https://www.elnuevodia.com/corresponsalias/washington-dc/notas/justicia-federal-accede-a-que-el-interdicto-que-freno-los-despidos-de-tres-miembros-de-la-junta-fiscal-sea-permanente/', 'El Nuevo Día, 31-8-2026', 'aceptó este lunes que sea permanente el interdicto de la jueza María Antongiorgi Jordán'),
    'l41': (MET + '2023/03/03/jueza-swain-deja-sin-efecto-la-nueva-reforma-laboral/', 'Metro, 3-3-2023', 'buscaba recuperar derechos de los trabajadores que se perdieron con la implantada en el 2017'),
    'l41b': (MET + '2023/08/11/camara-evalua-acudir-al-supremo-de-eeuu-tras-fallo-sobre-reforma-laboral/', 'Metro, 11-8-2023', 'fuera confirmado por el Primer Circuito de Apelaciones'),
    'judge': (W + 'United_States_federal_judge', 'Wikipedia: US federal judge', 'shall be nominated by the president and confirmed by the Senate'),
    'sv': ('https://www.law.cornell.edu/supremecourt/text/15-108', 'Puerto Rico v. Sánchez Valle (2016)', 'The Double Jeopardy Clause bars Puerto Rico and the United States from successively prosecuting a single person for the same conduct under equivalent criminal laws'),
    'vm': ('https://www.law.cornell.edu/supremecourt/text/20-303', 'United States v. Vaello Madero (2022)', 'The Constitution does not require Congress to extend SSI benefits to residents of Puerto Rico'),
    'scpr': (W + 'Supreme_Court_of_Puerto_Rico', 'Wikipedia: Supreme Court of Puerto Rico', 'are appointed by the Governor of Puerto Rico and confirmed by majority vote by the Senate'),
    'genera': (W + 'Puerto_Rico_Electric_Power_Authority', 'Wikipedia: PREPA', 'took over operation of the island\'s power plants'),
    'luma': (W + 'Puerto_Rico_Electric_Power_Authority', 'Wikipedia: PREPA', 'sued Luma in December 2025 to cancel its contract with the company'),
    'luma26': ('https://claridadpuertorico.com/la-mala-administracion-de-luma-se-la-cobran-al-pueblo/', 'Claridad, 23-12-2026', 'necesita un desembolso de $1,200 millones para operar la red eléctrica'),
    'gov24': (CEE + 'GOBERNADOR_Resumen.xml', {'es': 'CEE: gobernación 2024', 'en': 'State Elections Commission: governor 2024'}, '526020'),
    'pl24': (CEE + 'PLEBISCITO_Resumen.xml', {'es': 'CEE: plebiscito 2024', 'en': 'State Elections Commission: plebiscite 2024'}, '620782'),
    'may24': (CEE + 'ALCALDES_Municipios.xml', {'es': 'CEE: alcaldías 2024', 'en': 'State Elections Commission: mayors 2024'}, '48957'),
    'sen24': (CEE + 'SENADORES_POR_ACUMULACION_Resumen.xml', {'es': 'CEE: Senado por acumulación 2024', 'en': 'State Elections Commission: Senate at large 2024'}, '178575'),
    'hou24': (CEE + 'REPRESENTANTES_POR_DISTRITO_Distritos_Representativos.xml', {'es': 'CEE: Cámara por distrito 2024', 'en': 'State Elections Commission: House by district 2024'}, 'Distrito Rep. 01'),
    'sen': ('https://senado.pr.gov/senadores', {'es': 'Senado de Puerto Rico', 'en': 'Senate of Puerto Rico'}, 'Partido Nuevo Progresista'),
    'g04': ('https://electionspuertorico.org/2004/gobernador.html', {'es': 'Elecciones en Puerto Rico: 2004', 'en': 'Elections in Puerto Rico: 2004'}, None),
    'p17': (EPR + '2017/municipalities.php', {'es': 'Elecciones en Puerto Rico: 2017', 'en': 'Elections in Puerto Rico: 2017'}, '2,260,804'),
    'connolly': (MIA + 'connolly/1897/01/socnat.htm', 'James Connolly, Socialism and Nationalism (1897)', 'unless you set about the organisation of the Socialist Republic your efforts would be in vain'),
    'lenin': (MIA + 'lenin/works/1916/jan/x01.htm', 'Lenin, The Socialist Revolution and the Right of Nations to Self-Determination (1916)', 'The proletariat must demand the right of political secession for the colonies'),
    'marx70': (MIA + 'marx/works/1870/letters/70_04_09.htm', 'Marx, carta a Meyer y Vogt / letter to Meyer and Vogt (1870)', 'not a question of abstract justice or humanitarian sentiment but the first condition of their own social emancipation'),
    'marx71': (MIA + 'marx/works/1871/civil-war-france/ch05.htm', 'Marx, The Civil War in France (1871)', 'Instead of deciding once in three or six years which member of the ruling class was to misrepresent the people in Parliament'),
    'marx71c': (MIA + 'marx/works/1871/civil-war-france/ch05.htm', 'Marx, The Civil War in France (1871)', 'responsible and revocable at short terms'),
    'che': (MIA + 'guevara/1964/12/11.htm', 'Che Guevara, ONU / UN (1964)', 'We express our solidarity with the people of Puerto Rico and their great leader, Pedro Albizu Campos'),
    'atc': ('https://againstthecurrent.org/atc191/p5117/', 'Against the Current (2017)', 'Austerity is not inevitable, it is the policy that global capital seeks to impose to make us pay for its crisis.'),
    'jay': (W + 'Jayuya_Uprising', 'Wikipedia: Jayuya', 'The United States sent ten P-47 Thunderbolt fighter planes'),
    'ponce': (W + 'Ponce_massacre', 'Wikipedia: Ponce massacre', 'a peaceful civilian march turned into a police shooting in which 17 civilians, one policeman and one National Guardsman were killed'),
    'faln': (W + 'Fraunces_Tavern', 'Wikipedia: Fraunces Tavern', 'killing four people and injuring more than 50 others'),
    'ross': (W + 'Governor_of_Puerto_Rico', 'Wikipedia: Governor of Puerto Rico', 'announced his resignation after two weeks of protests and demonstrations in Puerto Rico'),
}
b = lambda es, en: {'es': es, 'en': en}

STATUS = {
    '1967': dict(title=b('1967: gana el Estado Libre Asociado', '1967: Commonwealth wins'), ask=[b('Tres opciones: Estado Libre Asociado, estadidad o independencia.', 'Three options: Commonwealth, statehood or independence.')],
                 camp=b('El Partido Estadista Republicano, el principal partido estadista, boicoteó la consulta.', 'The Partido Estadista Republicano, the main pro-statehood party, boycotted the vote.'), src=['w67']),
    '1993': dict(title=b('1993: el ELA aventaja a la estadidad', '1993: Commonwealth edges out statehood'), ask=[b('Tres opciones: Estado Libre Asociado, estadidad o independencia.', 'Three options: Commonwealth, statehood or independence.')], src=[]),
    '1998': dict(title=b('1998: gana «Ninguna de las anteriores»', '1998: “None of the above” wins'), ask=[b('Cinco columnas: ELA «territorial», libre asociación, estadidad, independencia y ninguna de las anteriores.', 'Five columns: “territorial” Commonwealth, free association, statehood, independence and none of the above.')],
                 camp=b('Quienes defendían el ELA, entre otros sectores, llamaron a votar por «Ninguna de las anteriores» porque rechazaban cómo la papeleta definía el ELA.', 'Commonwealth supporters, among others, urged a vote for “None of the above” because they rejected how the ballot defined Commonwealth.'),
                 after=b('Un informe del Congreso concluyó en 2011 que, sin opciones que el propio Congreso acepte, el debate da pocos o ningún resultado concluyente.', 'A congressional report concluded in 2011 that without options acceptable to Congress itself the debate yields few or no conclusive results.'), src=['w98']),
    '2012': dict(title=b('2012: mayoría contra el estatus actual', '2012: a majority against the present status'), ask=[b('Pregunta 1: ¿seguir con la condición territorial actual?', 'Question 1: keep the present territorial status?'), b('Pregunta 2: ¿qué opción no territorial se prefiere? Casi medio millón de papeletas quedó en blanco.', 'Question 2: which non-territorial option? Almost half a million ballots were left blank.')],
                 camp=b('El liderato del PPD recomendó votar «Sí» en la primera pregunta y dejar la segunda en blanco, como protesta contra lo que llamó un proceso antidemocrático y una trampa.', 'PPD leaders recommended voting “Yes” on the first question and leaving the second blank, in protest at what they called an anti-democratic process and a trap.'),
                 after=b('Las papeletas en blanco le dieron al Congreso la oportunidad de ignorar el resultado, y eso hizo.', 'The blank ballots gave Congress an opportunity to ignore the result, and it did.'), src=['w12']),
    '2017': dict(title=b('2017: 97% de estadidad con 23% de participación', '2017: 97% for statehood on a 23% turnout'), ask=[b('Tres opciones: estadidad, libre asociación o independencia, y el estatus territorial actual, añadido a petición del gobierno de Trump.', 'Three options: statehood, free association or independence, and the present territorial status, added at the Trump administration’s request.')],
                 camp=b('El boicot, encabezado por el PPD, explica la baja participación.', 'The low turnout is attributed to a boycott led by the PPD.'), src=['w17']),
    '2020': dict(title=b('2020: estadidad, sí o no', '2020: statehood, yes or no'), ask=[b('Una sola pregunta: ¿debe Puerto Rico ser admitido de inmediato como estado? Sí o no.', 'A single yes-or-no question on becoming a state of the Union.')],
                 camp=b('La anunció la gobernadora Wanda Vázquez Garced (PNP). El PPD y el PIP se opusieron a la estadidad.', 'Governor Wanda Vázquez Garced (PNP) announced it. The PPD and the PIP opposed statehood.'),
                 after=b('El Departamento de Justicia federal no aprobó la consulta, que no obligaba al Congreso.', 'The US Department of Justice did not approve the vote, which did not bind Congress.'), src=['w20']),
    '2024': dict(title=b('2024: la estadidad gana sin la mayoría de las papeletas', '2024: statehood wins without a majority of ballots'), ask=[b('Tres opciones: estadidad, libre asociación o independencia. El estatus actual no estaba en la papeleta.', 'Three options: statehood, free association or independence. The present status was not on the ballot.')],
                 camp=b('El PPD, el MVC y el PIP denunciaron la consulta; hubo llamados al boicot y a dejar la papeleta en blanco o anularla.', 'The PPD, the MVC and the PIP denounced the vote; there were calls to boycott it and to leave the ballot blank or spoil it.'),
                 after=b('La consulta no obliga a nadie en Washington. La última medida que avanzó, la Ley del Estatus de Puerto Rico, pasó la Cámara federal en 2022 y murió sin aprobarse en el Senado.', 'The vote binds nobody in Washington. The last bill to advance, the Puerto Rico Status Act, passed the US House in 2022 and never passed the Senate.'), src=['w24', 'w24c', 'e24']),
}

EXPLAIN = {
    'gov': [
        (b('¿Cómo funcionó la Alianza en 2024?', 'How did the 2024 Alianza work?'), b('El Código Electoral prohíbe que una persona corra por dos partidos. El PIP y el MVC acordaron no competir entre sí: el PIP llevó a Juan Dalmau a la gobernación y el MVC postuló solo un nombre de trámite, que sacó 1,522 votos. Quien apoyaba al MVC tenía que hacer un «voto mixto» para llegar a Dalmau.', 'The Electoral Code bars a person from running for two parties. The PIP and the MVC agreed not to compete with each other: the PIP ran Juan Dalmau for governor and the MVC only a token name, who got 1,522 votes. MVC supporters had to cast a “mixed vote” to reach Dalmau.'), ['el24', 'el24v', 'gov24']),
        (b('¿Por qué faltan Canóvanas y Florida antes de 1972?', 'Why are Canóvanas and Florida missing before 1972?'), b('No eran municipios aparte. Canóvanas era barrio de Loíza hasta 1970 y Florida se fundó en 1971.', 'They weren’t separate municipalities. Canóvanas was a district of Loíza until 1970, and Florida was founded in 1971.'), ['can', 'cane', 'flo']),
        (b('¿Cómo se calculan los porcentajes?', 'How are the percentages calculated?'), b('Sobre los votos por candidaturas, incluidos los nombres escritos («Otros»). No cuentan las papeletas en blanco, nulas o mal votadas. Sumamos los precintos de cada municipio y comprobamos que cada columna diera el total oficial de la isla.', 'Out of votes for candidates, write-ins (“Others”) included. Blank, void and overvoted ballots don’t count. We added up the precincts of each municipality and checked that every column matches the official total for the island.'), ['gov24']),
    ],
    'status': [
        (b('¿Obliga a algo un plebiscito?', 'Does a plebiscite bind anyone?'), b('No. La Constitución de Estados Unidos deja los territorios en manos del Congreso, y ninguna de las siete consultas lo obligó a actuar.', 'No. The US Constitution leaves the territories in the hands of Congress, and none of the seven votes obliged it to act.'), ['terr', 'w20n', 'e24']),
        (b('¿Por qué hay más de un porcentaje?', 'Why is there more than one percentage?'), b('Las barras cuentan todas las papeletas, también las que quedaron en blanco por protesta. Debajo está la parte del electorado inscrito. El resultado oficial suele contar solo las papeletas con una opción marcada.', 'The bars count every ballot, including those left blank in protest. Below them is the share of registered voters. The official result usually counts only ballots with an option marked.'), ['pl24']),
    ],
    'mayors': [
        (b('¿Qué puede hacer un municipio?', 'What can a municipality do?'), b('Cada municipio elige una alcaldía con mucho poder ejecutivo y una legislatura municipal de una sola cámara.', 'Each municipality elects a strong mayor and a single-chamber municipal legislature.'), ['muni']),
        (b('¿Qué fue el Fondo de Equiparación?', 'What was the Equalisation Fund?'), b('Un fondo que repartía dinero a los municipios. Su eliminación bajo PROMESA privó a casi la mitad de ellos de una fuente sustancial de recursos.', 'A fund that shared money out among municipalities. Its elimination under PROMESA stripped almost half of them of a substantial source of income.'), ['fam']),
    ],
    'leg': [
        (b('¿Por qué hay más escaños que distritos?', 'Why are there more seats than districts?'), b('El Senado elige dos personas en cada uno de 8 distritos y la Cámara una en cada uno de 40. El resto entra por acumulación, con votos de toda la isla. La Constitución añade escaños para garantizar la representación de las minorías.', 'The Senate elects two people in each of 8 districts and the House one in each of 40. The rest are elected at large, by the whole island. The Constitution adds seats to guarantee representation of minorities.'), ['mino', 'sen']),
    ],
    'power': [
        (b('¿Quién paga la Junta?', 'Who pays for the board?'), b('Puerto Rico. La ley obliga al gobierno a separar fondos que la legislatura no puede tocar. Según la Oficina de Gerencia y Presupuesto, PROMESA ha costado $1,980 millones, de ellos unos $498 millones en gastos de la propia Junta.', 'Puerto Rico. The law makes the government set funds aside that the legislature can’t touch. According to the government’s budget office, PROMESA has cost $1.98 billion, some $498 million of it the board’s own spending.'), ['p2127', 'cost']),
        (b('¿Cuándo se va la Junta?', 'When does the board leave?'), b('Cuando ella misma certifique que Puerto Rico tiene acceso adecuado al crédito y que ha tenido presupuestos balanceados al menos cuatro años fiscales seguidos.', 'When it certifies itself that Puerto Rico has adequate access to credit and has balanced its budgets for at least four fiscal years in a row.'), ['p2149']),
    ],
}

NOTES = {'gov': {
    '2016': (b('Ricardo Rosselló renunció en 2019 tras dos semanas de protestas masivas.', 'Ricardo Rosselló resigned in 2019 after two weeks of mass protests.'), ['ross']),
}}

F = lambda es, en, *s: (b(es, en), s[0])
POWER = {'big': {'n': '0', 'text': b('votos finales tiene el pueblo de Puerto Rico en el Congreso, en la elección presidencial y en la Junta que controla su presupuesto.', 'final votes for the people of Puerto Rico in Congress, in the presidential election and on the board that controls their budget.')}, 'tiers': [
    dict(us=True, title=b('En Washington: Puerto Rico no elige a nadie', 'In Washington: Puerto Rico elects nobody'), down=b('nombran a la Junta y a la judicatura federal', 'appoint the board and the federal judges'), boxes=[
        dict(id='congress', name=b('Congreso de EE. UU.', 'US Congress'), how=b('Tiene la última palabra sobre todo', 'Has the last word on everything'), facts=[
            F('La cláusula territorial le da al Congreso la administración y el control de los territorios.', 'The Territorial Clause gives Congress the management and control of the territories.', 'terr'),
            F('La Constitución de Puerto Rico entró en vigor en 1952 con la aprobación del Congreso.', 'Puerto Rico’s Constitution took effect in 1952 with the approval of Congress.', 'const'),
            F('Un tribunal federal de apelaciones dijo en 1993 que el Congreso puede derogarla por su cuenta.', 'A federal appeals court said in 1993 that Congress may repeal it unilaterally.', 'c11'),
            F('Puerto Rico envía a la Cámara a un comisionado residente, que puede votar en comités pero no en la aprobación final de las leyes.', 'Puerto Rico sends the House a Resident Commissioner, who can vote in committee but not on final passage of laws.', 'rc'),
            F('Desde el 3 de enero de 2025 lo es Pablo José Hernández Rivera (PPD).', 'Pablo José Hernández Rivera (PPD) has held the post since 3 January 2025.', 'rcn')]),
        dict(id='president', name=b('Presidencia de EE. UU.', 'US President'), how=b('Quien vive en la isla no vota por ella', 'Residents of the island can’t vote for it'), facts=[
            F('Quien reside en Puerto Rico no puede votar en las elecciones presidenciales.', 'Residents of Puerto Rico cannot vote in presidential elections.', 'pres'),
            F('La Presidencia nombra a las siete personas de la Junta de Supervisión Fiscal.', 'The president appoints the seven members of the Oversight Board.', 'p2121'),
            F('También nomina a la judicatura federal, que confirma el Senado de Estados Unidos.', 'The president also nominates federal judges, whom the US Senate confirms.', 'judge')]),
        dict(id='scotus', name=b('Tribunal Supremo de EE. UU.', 'US Supreme Court'), how=b('Fija qué derechos llegan a la isla', 'Decides which rights reach the island'), facts=[
            F('2016, Sánchez Valle: Puerto Rico y Estados Unidos no pueden procesar dos veces a la misma persona por la misma conducta.', '2016, Sánchez Valle: Puerto Rico and the United States can’t prosecute the same person twice for the same conduct.', 'sv'),
            F('2022, Vaello Madero: la Constitución no obliga al Congreso a pagar el Seguro Social Suplementario (SSI) a quien vive en Puerto Rico.', '2022, Vaello Madero: the Constitution does not oblige Congress to pay Supplemental Security Income to residents of Puerto Rico.', 'vm')])]),
    dict(us=True, title=b('Impuestos a la isla: nadie los eligió', 'Imposed on the island: nobody elected them'), down=b('pueden frenar presupuestos y anular leyes de quienes sí fueron elegidos', 'can stop budgets and strike down laws made by those who were elected'), boxes=[
        dict(id='board', name=b('Junta de Supervisión Fiscal', 'Oversight Board'), how=b('Siete personas; las nombra la Presidencia', 'Seven people, appointed by the president'), facts=[
            F('El gobernador o la gobernadora tiene silla en la Junta, pero sin voto.', 'The governor has a seat on the board, but no vote.', 'p2121g'),
            F('Decide a su sola discreción si cada presupuesto cumple con el plan fiscal.', 'It decides at its sole discretion whether each budget complies with the fiscal plan.', 'p2142'),
            F('Puede impedir que se aplique una ley aprobada en Puerto Rico.', 'It can prevent a law passed in Puerto Rico from being applied.', 'p2144'),
            F('Ni la gobernación ni la legislatura pueden supervisarla.', 'Neither the governor nor the legislature may oversee it.', 'p2128'),
            F('En agosto de 2025 Donald Trump mandó cartas de despido a cinco de las siete personas, y luego a una sexta.', 'In August 2025 Donald Trump sent dismissal notices to five of the seven members, and later to a sixth.', 'crs'),
            F('El 31 de agosto de 2026 el gobierno federal aceptó que quede permanente la orden que frenó tres de esos despidos. La lista completa de quienes la componen hoy: no hay información verificada.', 'On 31 August 2026 the federal government accepted that the order blocking three of those dismissals become permanent. The full list of today’s members: no verified information.', 'inj')]),
        dict(id='fedcourt', name=b('Tribunal federal en Puerto Rico', 'Federal court in Puerto Rico'), how=b('La Presidencia nomina, el Senado de EE. UU. confirma', 'The president nominates, the US Senate confirms'), facts=[
            F('Su judicatura la nomina la Presidencia y la confirma el Senado de Estados Unidos.', 'Its judges are nominated by the president and confirmed by the US Senate.', 'judge'),
            F('En marzo de 2023 la jueza Laura Taylor Swain anuló, a petición de la Junta, la Ley 41, que devolvía derechos laborales perdidos en 2017.', 'In March 2023 judge Laura Taylor Swain struck down, at the board’s request, Law 41, which restored labour rights lost in 2017.', 'l41'),
            F('El Primer Circuito de Apelaciones confirmó la anulación.', 'The First Circuit Court of Appeals upheld the ruling.', 'l41b')])]),
    dict(title=b('Elegidos en Puerto Rico', 'Elected in Puerto Rico'), down=b('nombran o contratan', 'appoint or hire'), boxes=[
        dict(id='governor', name=b('Gobernación', 'Governor'), how=b('Jenniffer González (PNP), 41.2% en 2024', 'Jenniffer González (PNP), 41.2% in 2024'), facts=[
            F('Jenniffer González Colón (PNP) ganó en 2024 con 526,020 votos.', 'Jenniffer González Colón (PNP) won in 2024 with 526,020 votes.', 'gov24'),
            F('Su presupuesto tiene que pasar por la Junta.', 'The governor’s budget has to pass the board.', 'p2142')]),
        dict(id='legislature', name=b('Asamblea Legislativa', 'Legislature'), how=b('28 en el Senado, 53 en la Cámara', '28 in the Senate, 53 in the House'), facts=[
            F('El PNP tiene 19 de los 28 escaños del Senado.', 'The PNP holds 19 of the 28 Senate seats.', 'sen'),
            F('Aprueba leyes que la Junta puede bloquear.', 'It passes laws that the board can block.', 'p2144')]),
        dict(id='towns', name=b('78 municipios', '78 municipalities'), how=b('Alcaldía y legislatura municipal', 'Mayor and municipal legislature'), facts=[
            F('Cada municipio elige alcaldía y legislatura municipal.', 'Each municipality elects a mayor and a municipal legislature.', 'muni'),
            F('Perdieron el Fondo de Equiparación bajo PROMESA.', 'They lost the Equalisation Fund under PROMESA.', 'fam')])]),
    dict(title=b('Nombrados o contratados desde aquí', 'Appointed or hired from here'), boxes=[
        dict(id='scpr', name=b('Tribunal Supremo de Puerto Rico', 'Supreme Court of Puerto Rico'), how=b('Nombra la gobernación, confirma el Senado', 'Appointed by the governor, confirmed by the Senate'), facts=[
            F('La gobernación nombra y el Senado de Puerto Rico confirma por mayoría.', 'The governor appoints and the Senate of Puerto Rico confirms by majority.', 'scpr')]),
        dict(id='power-co', name=b('Electricidad: LUMA y Genera', 'Electricity: LUMA and Genera'), how=b('Empresas privadas con contrato público', 'Private companies on a public contract'), facts=[
            F('Genera PR, subsidiaria de New Fortress Energy, opera las plantas públicas desde 2023.', 'Genera PR, a subsidiary of New Fortress Energy, has run the public power plants since 2023.', 'genera'),
            F('En diciembre de 2025 el gobierno demandó a LUMA, que opera la red, para cancelar su contrato.', 'In December 2025 the government sued LUMA, which runs the grid, to cancel its contract.', 'luma'),
            F('En diciembre de 2026 LUMA dijo en el tribunal que necesita $1,200 millones para operar la red.', 'In December 2026 LUMA told the court it needs $1.2 billion to run the grid.', 'luma26')])]),
]}

CMT = {
    'gov': b("""Durante medio siglo dos partidos se turnaron la administración de la colonia. En 2004 el PPD y el PNP sumaban el 97% de los votos; en 2024, menos del 63% {g04}. Juan Dalmau, independentista, quedó segundo con el 30.7% y ganó siete municipios, San Juan y Caguas entre ellos {gov24}. Eso no cayó del cielo: viene de las calles que tumbaron a Ricardo Rosselló en 2019 {ross}, de la quiebra, de los apagones y de décadas de lucha que la represión no pudo borrar {duo}.

De todo lo que había en la papeleta, la Alianza del PIP y el MVC era la mejor opción. Eso no la hace buena para la clase trabajadora. Sus diez puntos de 2024 prometen un gobierno honesto y cancelar los contratos de LUMA y Genera, pero no dicen una palabra sobre no pagar la deuda, y en vez de la independencia ofrecen una asamblea de estatus {prog}. Rafael Bernabe, entonces senador del MVC, lo aclaró él mismo: la alianza no es independentista {bern23} y ninguno de los dos partidos es socialista {bern}. Comunistas de aquí lo resumieron bien: romper con el bipartidismo es necesario, pero no es suficiente {rumbo}.

El MVC ya votó por buscar una sola columna con el PIP para 2028 {mvc26}. Otra papeleta no cambia nada por sí sola. James Connolly lo escribió para Irlanda: quien cambia la bandera sin organizar la república socialista trabaja en vano {connolly}.

Para valer la pena, la Alianza tiene que salir de la campaña y entrar en los barrios. Después de María, los Centros de Apoyo Mutuo dieron de comer a la gente y levantaron conciencia política a la vez, sin esperar al gobierno {cam}. Ese es el trabajo: comedores, brigadas, lucha por la vivienda, comités de trabajadores, todos los días y no cada cuatro años. El poder se construye ahí. El voto, cuando más, lo refleja.""",
             """For half a century two parties took turns managing the colony. In 2004 the PPD and the PNP had 97% of the vote between them; in 2024, less than 63% {g04}. Juan Dalmau, who stands for independence, came second with 30.7% and won seven municipalities, San Juan and Caguas among them {gov24}. That did not fall from the sky: it comes from the streets that brought down Ricardo Rosselló in 2019 {ross}, from the bankruptcy, from the blackouts, and from decades of struggle that repression could not erase {duo}.

Of everything on the ballot, the Alianza of the PIP and the MVC was the best option. That does not make it good for the working class. Its ten points of 2024 promise honest government and an end to the LUMA and Genera contracts, but say not one word about refusing to pay the debt, and in place of independence they offer a status assembly {prog}. Rafael Bernabe, then a senator for the MVC, made it clear himself: the alliance does not stand for independence {bern23}, and neither party is a socialist party {bern}. Communists here summed it up well: breaking with the two-party system is necessary, but it is not enough {rumbo}.

The MVC has already voted to seek a single ticket with the PIP for 2028 {mvc26}. Another ballot changes nothing by itself. James Connolly wrote it of Ireland: whoever changes the flag without organising the socialist republic works in vain {connolly}.

To be worth anything, the Alianza has to leave the campaign trail and go into the neighbourhoods. After María, the mutual aid centres fed people and raised political consciousness at the same time, without waiting for the government {cam}. That is the work: community kitchens, brigades, housing struggles, workers’ committees, every day and not every four years. Power is built there. The vote, at most, reflects it."""),
    'status': b("""Siete veces le han preguntado a Puerto Rico qué quiere ser y siete veces ha mandado el mismo: el Congreso. Ninguna consulta lo obligó a nada {w20n}. Un amo que organiza encuestas sobre la libertad, y luego las archiva, sigue siendo un amo.

Los números tampoco dicen lo que pregona el PNP. En 2017 la estadidad sacó 97% porque el resto del país se quedó en su casa: votó el 23% {p17}. En 2024 ganó con 620,782 votos, el 31% del electorado inscrito, mientras más de 180,000 personas entregaban la papeleta en blanco {pl24}. La independencia y la libre asociación juntas pasaron de 438,000 votos.

El PPD tampoco es salida: es el partido que construyó este arreglo. Una legislatura dominada por el PPD aprobó en 1948 la Ley de la Mordaza, que hizo delito hablar de independencia y hasta tener la bandera {gag}. Cuatro años después, su líder, Luis Muñoz Marín, impulsó la constitución del Estado Libre Asociado {ppd52}: la misma colonia con otro nombre.

Lenin exigía que la clase trabajadora del país opresor reclame para las colonias el derecho a separarse {lenin}. Marx decía de Irlanda que su emancipación nacional era la primera condición de la emancipación social de la clase obrera inglesa {marx70}. Vale igual para quien trabaja en Nueva York o en Orlando: el mismo capital que recorta escuelas aquí recorta salarios allá.

Un pueblo colonizado tiene derecho a resistir por los medios que decida, también con las armas. A la insurrección de Jayuya, en 1950, Estados Unidos respondió con aviones de guerra {jay}. Reconocer ese derecho no es aplaudir todo acto: la bomba de las FALN en Fraunces Tavern, en 1975, mató a cuatro personas {faln}, y atacar a civiles no libera a nadie.

La salida es la independencia, ganada por un pueblo organizado y no concedida por un comité en Washington.""",
                """Seven times Puerto Rico has been asked what it wants to be, and seven times the same master has decided: Congress. No vote ever bound it to anything {w20n}. A master who runs polls on freedom and then files them away is still a master.

Nor do the numbers say what the PNP claims. In 2017 statehood took 97% because the rest of the country stayed home: 23% voted {p17}. In 2024 it won with 620,782 votes, 31% of registered voters, while more than 180,000 people handed in a blank ballot {pl24}. Independence and free association together passed 438,000 votes.

The PPD is no way out either: it is the party that built this arrangement. In 1948 a legislature dominated by the PPD passed the Gag Law, which made it a crime to speak of independence or even to own the flag {gag}. Four years later its leader, Luis Muñoz Marín, pushed through the constitution of the Commonwealth {ppd52}: the same colony under another name.

Lenin insisted that the workers of the oppressor country demand the colonies’ right to secede {lenin}. Marx said of Ireland that its national emancipation was the first condition of the English working class’s own social emancipation {marx70}. The same goes for whoever works in New York or Orlando: the capital that cuts schools here cuts wages there.

A colonised people has the right to resist by the means it chooses, arms included. The United States answered the Jayuya uprising of 1950 with warplanes {jay}. Recognising that right is not applauding every act: the FALN’s bomb at Fraunces Tavern in 1975 killed four people {faln}, and attacking civilians frees nobody.

The way out is independence, won by an organised people and not granted by a committee in Washington."""),
    'mayors': b("""Las 78 alcaldías siguen en manos de los dos partidos de siempre. Pero en San Juan Manuel Natal, del MVC, sacó 48,957 votos contra 57,039 del PNP {may24}: el muro tiene grietas.

El municipio es donde la gente siente primero la colonia. El gobierno de Ricardo Rosselló puso la eliminación del Fondo de Equiparación en su plan fiscal, la Junta lo certificó, y casi la mitad de los municipios perdió una fuente sustancial de recursos {fam}. Colonia y gobierno colonial recortaron juntos. Cada peso que se le quita a un municipio sale de los servicios de su gente. La austeridad no es inevitable: es la política con la que el capital hace que paguemos su crisis {atc}.

Marx vio en la Comuna de París otra manera de gobernar una ciudad: concejales elegidos en cada barrio, responsables ante su gente y revocables a corto plazo {marx71c}. Un municipio así, con asambleas de barrio que decidan el presupuesto, puede ser escuela de poder popular. Exijamos que vuelvan los fondos sin condiciones, y que los administre el pueblo y no el caudillo de turno.""",
                """All 78 town halls are still in the hands of the same two parties. But in San Juan Manuel Natal of the MVC took 48,957 votes against the PNP’s 57,039 {may24}: the wall has cracks.

The municipality is where people feel the colony first. Ricardo Rosselló’s government wrote the elimination of the Equalisation Fund into its fiscal plan, the board certified it, and almost half the municipalities lost a substantial source of income {fam}. Colonial power and colonial government did the cutting together. Every dollar taken from a municipality comes out of its people’s services. Austerity is not inevitable: it is the policy by which capital makes us pay for its crisis {atc}.

In the Paris Commune Marx saw another way to govern a city: councillors elected in every ward, answerable to their people and revocable at short terms {marx71c}. A municipality like that, with neighbourhood assemblies deciding the budget, can be a school of people’s power. Let us demand the funds back without conditions, run by the people and not by the local boss of the day."""),
    'leg': b("""Con el 43% de los votos por distrito, el PNP se llevó 30 de los 40 escaños de distrito de la Cámara {hou24}. En el Senado tiene 19 de 28 {sen}. El sistema de distritos convierte una minoría de votos en una aplanadora.

La candidatura más votada al Senado por acumulación en toda la isla fue la de una independentista, María de Lourdes Santiago, con 178,575 votos {sen24}. Mucha gente quiere salir de esto. Pero un voto no organiza a nadie.

Aun así, nadie debe confundir el Capitolio con el poder. Cuando la legislatura quiso devolver derechos que la reforma laboral de 2017 les quitó a los trabajadores, la Junta demandó y una jueza federal anuló la ley {l41}. Marx se burlaba de un parlamento donde el pueblo decide cada tres o seis años qué miembro de la clase dominante lo va a representar mal {marx71}. En una colonia es peor: ni siquiera esos mandan.

Un escaño sirve, cuando más, como tribuna: para denunciar y para llevar adentro la voz de la huelga y de la comunidad. Los derechos laborales y el fin de la Junta se ganan afuera, en el taller, en la calle y en el barrio.""",
             """With 43% of the district vote, the PNP took 30 of the 40 district seats in the House {hou24}. In the Senate it has 19 of 28 {sen}. The district system turns a minority of votes into a steamroller.

The most-voted at-large candidate for the Senate on the whole island stands for independence: María de Lourdes Santiago, with 178,575 votes {sen24}. Many people want out of this. But a vote organises nobody.

Even so, nobody should mistake the Capitol for power. When the legislature tried to give back rights that the 2017 labour reform had taken from workers, the board sued and a federal judge struck the law down {l41}. Marx mocked a parliament where the people decide every three or six years which member of the ruling class is to misrepresent them {marx71}. In a colony it is worse: not even those are in charge.

A seat is worth, at most, what a platform is worth: to denounce, and to carry the voice of the strike and the community inside. Labour rights and an end to the board are won outside, in the workplace, in the street and in the neighbourhood."""),
    'power': b("""Este cuadro es el retrato de una colonia. Arriba mandan quienes Puerto Rico no elige; abajo gobiernan, hasta donde los dejan, quienes sí. La Junta decide el presupuesto a su sola discreción {p2142}, nadie en la isla puede supervisarla {p2128}, y encima la pagamos: PROMESA va por $1,980 millones {cost}. Es el gobierno de los bonistas.

Trump quiso botar a la mayoría de la Junta y el tribunal lo frenó {inj}. Ninguno de los dos pleitos es nuestro. No queremos una Junta mejor ni otra escogida por otro presidente: queremos que se vaya.

La colonia ya enseñó cómo responde a quien la desafía: en 1937, bajo un gobernador nombrado por Estados Unidos, la policía abrió fuego contra una marcha pacífica en Ponce y murieron 19 personas, 17 de ellas civiles {ponce}. En 1964 Che Guevara llevó la solidaridad con Puerto Rico y con Pedro Albizu Campos a la tribuna de la ONU {che}. Esa solidaridad entre pueblos hace falta hoy.

Exigimos: abolir la Junta, cancelar toda la deuda, sacar a LUMA y a Genera y poner la electricidad en manos públicas, dirigida por sus trabajadores y las comunidades y no por políticos, y la independencia, con el poder en manos de quienes trabajan esta tierra.""",
               """This chart is the portrait of a colony. At the top, those Puerto Rico does not elect give the orders; below, those it does elect govern as far as they are allowed. The board decides the budget at its sole discretion {p2142}, nobody on the island may oversee it {p2128}, and we pay for it on top: PROMESA has reached $1.98 billion {cost}. It is government by bondholders.

Trump tried to sack most of the board and the court stopped him {inj}. Neither side of that lawsuit is ours. We don’t want a better board, or one picked by another president: we want it gone.

The colony has already shown how it answers those who defy it: in 1937, under a US-appointed governor, police opened fire on a peaceful march in Ponce and 19 people died, 17 of them civilians {ponce}. In 1964 Che Guevara took solidarity with Puerto Rico and with Pedro Albizu Campos to the floor of the UN {che}. That solidarity between peoples is needed today.

We demand: abolish the board, cancel the whole debt, throw out LUMA and Genera and put electricity in public hands, run by its workers and the communities and not by politicians, and independence, with power in the hands of those who work this land."""),
}

assert not set(SRC) & set(ET.SRC)
SRC.update(ET.SRC); EXPLAIN.update(ET.EXPLAIN); CMT.update(ET.CMT)
assert not set(SRC) & set(LT.SRC), set(SRC) & set(LT.SRC)
assert not set(EXPLAIN) & set(LT.EXPLAIN) and not set(CMT) & set(LT.CMT)
SRC.update(LT.SRC); EXPLAIN.update(LT.EXPLAIN); CMT.update(LT.CMT)
assert not set(SRC) & set(WT.SRC), set(SRC) & set(WT.SRC)
assert not set(EXPLAIN) & set(WT.EXPLAIN) and not set(CMT) & set(WT.CMT)
SRC.update(WT.SRC); EXPLAIN.update(WT.EXPLAIN); CMT.update(WT.CMT)
OUT = 'boriken/data/texts.json'
s_ = lambda k: {'url': SRC[k][0], 'name': SRC[k][1]}


def cite(t):
    order = list(dict.fromkeys(re.findall(r'\{(\w+)\}', t['es'])))
    assert set(order) == set(re.findall(r'\{(\w+)\}', t['en'])), set(order) ^ set(re.findall(r'\{(\w+)\}', t['en']))
    return {'text': {l: re.sub(r'\{(\w+)\}', lambda m: f'[{order.index(m[1]) + 1}]', t[l]) for l in t}, 'sources': [s_(k) for k in order]}


def page(u):
    raw = subprocess.run(['curl', '-sL', '--compressed', '--max-time', '40', u], capture_output=True).stdout
    if raw[:4] == b'%PDF':
        raw = subprocess.run(['pdftotext', '-layout', '-', '-'], input=raw, capture_output=True).stdout
    s = raw.decode('utf8', 'ignore') if b'ISO-8859-1' not in raw[:80] else raw.decode('latin-1')
    s = re.sub(r'<(script|style|sup)[^>]*>.*?</\1>', '', s, flags=re.S)
    return html.unescape(re.sub('<[^>]*>', ' ', s))


def check():
    from concurrent.futures import ThreadPoolExecutor
    n = lambda s: re.sub(r'[\W_]+', '', unicodedata.normalize('NFC', s)).lower()
    urls = list(dict.fromkeys(v[0] for v in SRC.values()))
    with ThreadPoolExecutor(12) as x:
        P = dict(zip(urls, map(n, x.map(page, urls))))
    for u in urls:
        if len(P[u]) < 1000:                 # a refusal or a slow answer: once more, alone
            time.sleep(1.5); P[u] = n(page(u))
    shut = [u for u in urls if P[u].startswith('justamoment')]
    bad = [(k, len(P[u])) for k, (u, _, q) in SRC.items() if q and u not in shut and n(q) not in P[u]]
    print(len(SRC), 'sources; passage not found:', bad or 'none', '; closed to scripts (open by hand):', shut or 'none')


if __name__ == '__main__':
    if '--check' in sys.argv:
        check()
        sys.exit()
    d = {'status': {y: {**v, 'src': [s_(k) for k in v['src']]} for y, v in STATUS.items()},
         'explain': {k: [{'q': q, 'a': a, 'src': [s_(x) for x in s]} for q, a, s in v] for k, v in EXPLAIN.items()},
         'notes': {k: {i: {'text': t, 'src': [s_(x) for x in s]} for i, (t, s) in v.items()} for k, v in NOTES.items()},
         'power': {**POWER, 'tiers': [{**x, 'boxes': [{**y, 'facts': [{'text': t, 'src': s_(k)} for t, k in y['facts']]} for y in x['boxes']]} for x in POWER['tiers']]},
         'measures': {k: {'text': t, 'src': [s_(x) for x in s]} for k, (t, s) in ET.MEASURE.items()},
         'timeline': [{'d': d, 'k': k, 'text': t, 'src': [s_(x) for x in s]} for d, k, t, s in ET.TIMELINE],
         'charts': {k: {**v, 'src': [s_(x) for x in v['src']]} for k, v in {**ET.CHARTS, **LT.CHARTS}.items()},
         'land': {'topic': {k: {'text': t, 'src': [s_(x) for x in s]} for k, (t, s) in LT.TOPIC.items()},
                  **{k: [{**x, 'src': [s_(y) for y in x['src']]} for x in v] for k, v in (('bases', LT.BASES), ('coast', LT.COAST))},
                  'toxic': {k: {**v, 'src': [{'url': v['src'][0], 'name': v['src'][1]}]} for k, v in LT.TOXIC.items()},
                  'time': {k: [{'d': d, 'text': t, 'src': [s_(x) for x in s]} for d, t, s in v] for k, v in LT.TIME.items()}},
         'work': {'topic': {k: {'text': t, 'src': [s_(x) for x in s]} for k, (t, s) in WT.TOPIC.items()}, 'density': WT.DENSITY,
                  **{k: [{**x, 'src': [s_(y) for y in x['src']]} for x in v] for k, v in (('unions', WT.UNIONS), ('fights', WT.FIGHTS))},
                  'rights': [{'t': t, 'items': [{'q': q, 'a': a, 'src': [s_(y) for y in s]} for q, a, s in v]} for t, v in WT.RIGHTS]},
         'commentary': {k: cite(v) for k, v in CMT.items()}}
    json.dump(d, open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
    used = json.dumps(d)
    print('texts.json', len(used) // 1024, 'KB; unused sources:', [k for k, v in SRC.items() if json.dumps(v[0]) not in used])
