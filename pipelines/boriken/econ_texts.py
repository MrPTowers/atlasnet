"""Texts of the tabs "Economía" and "Junta y deuda" (step 2), Spanish and English; texts.py builds and checks them with the rest.
SRC as in texts.py; X takes link and passage from the research files facts/E1-E5.json by id."""
import json

b = lambda es, en: {'es': es, 'en': en}
_F = {f'{f}:{x["id"]}': x for f in ('E1', 'E2', 'E3', 'E4', 'E5') for x in json.load(open(f'pipelines/boriken/facts/{f}.json'))['facts']}
X = lambda k, name: (_F[k]['src'], name, _F[k]['quote'])
W = 'https://en.wikipedia.org/wiki/'
DDEC, GAO = _F['E5:ii-decrees-2020-2024']['src'], 'https://naturalresources.house.gov/UploadedFiles/GAO_Report_-_Debt_Crisis_in_Puerto_Rico.pdf'
DN, GN = b('Departamento de Desarrollo Económico: informe de incentivos 2023-2024', 'Department of Economic Development: incentives report 2023-2024'), b('GAO: factores de la crisis de deuda (2018)', 'GAO: factors behind the debt crisis (2018)')
JSF, CRS = b('Junta de Supervisión Fiscal: deuda', 'Oversight Board: debt'), 'Congressional Research Service, R46788'
OGP = b('Gobierno de Puerto Rico: diez años de gastos de la Junta', 'Government of Puerto Rico: ten years of Board spending')
CNE = 'https://grupocne.org/2026/12/08/que-decidio-el-tribunal-supremo-sobre-luma/'
MIA = 'https://www.marxists.org/archive/'
END, PH, MT = 'El Nuevo Día', 'Primera Hora', 'Metro'
SRC = {
    'acs': ('https://www.census.gov/programs-surveys/acs/', b('Censo de EE. UU.: Encuesta sobre la Comunidad 2020-2024', 'US Census Bureau: American Community Survey 2020-2024'), None),
    'popest': ('https://www.census.gov/programs-surveys/popest.html', b('Censo de EE. UU.: estimados de población 2025', 'US Census Bureau: population estimates 2025'), None),
    'cph': ('https://www2.census.gov/library/publications/decennial/2010/cph-2/cph-2-53.pdf', b('Censo de EE. UU.: población por municipio 1970-2010', 'US Census Bureau: population by municipality 1970-2010'), None),
    'c60': ('https://www2.census.gov/library/publications/decennial/1960/population-volume-1/41887158v1p53ch3.pdf', b('Censo de EE. UU. de 1960', 'US Census of 1960'), None),
    'wmun': (W + 'Municipalities_of_Puerto_Rico', b('Wikipedia, página de cada municipio: censos 1920-1960 (suman el total oficial de la isla)', 'Wikipedia, page of each municipality: censuses 1920-1960 (they add up to the official island total)'), None),
    'lumae': ('https://energia.pr.gov/wp-content/uploads/sites/7/2026/10/FY2027-Q1_SAIDI_SAIFI.xlsx', b('LUMA, informe al Negociado de Energía (octubre de 2026)', 'LUMA, filing with the Energy Bureau (October 2026)'), None),
    'lmap': ('https://energia.pr.gov/wp-content/uploads/sites/7/2025/10/LUMA-Energy-Operational-Regions-Districts-and-Costumer-Counts.pdf', b('LUMA: mapa de distritos', 'LUMA: map of districts'), 'LUMA Energy Operational Regions,'),
    'excl': X('E1:luma-saidi-exclusions', b('Negociado de Energía de Puerto Rico', 'Puerto Rico Energy Bureau')),
    'eia73': X('E1:sj-saidi-2024-hours-total', b('Administración de Información de Energía de EE. UU.', 'US Energy Information Administration')),
    'ddmf': (DDEC, DN, 'Tabla 6. Municipios con mayores cantidades exentas reportadas, 2024'),
    'dd20': X('E5:exemptions-2024-mfg', DN), 'ddii': (DDEC, DN, 'De este total, $16.39 mil millones correspondieron a ingreso exento, equivalente a aproximadamente 91.7% del ingreso total'),
    'ddn': (DDEC, DN, 'Trámites únicos 2,833'), 'ddmed': (DDEC, DN, 'La mediana de ingreso total reportado fue de aproximadamente $383,985'),
    'ddaud': X('E5:audits-2025-noncompliance', DN), 'ddec22': X('E5:ii-decrees-2020-2024', DN),
    'l38': X('E5:ley38-4pct', MT), 'l38y': X('E5:ley38-2055', MT),
    'fy27': ('https://oversightboard.pr.gov/oversight-board-certifies-fiscal-year-2027-commonwealth-budget/', b('Junta de Supervisión Fiscal: presupuesto 2027', 'Oversight Board: 2027 budget'), 'certified the $33.6 billion fiscal year 2027 consolidated budget'),
    'boot': X('E5:wop-10yr', 'Wikipedia: Operation Bootstrap'), 's936': X('E5:sec936-description', 'Wikipedia: Economy of Puerto Rico'), 's936e': X('E5:sec936-phaseout', 'Wikipedia: Economy of Puerto Rico'),
    'gnp': X('E5:bea-gnp-gap', b('Oficina de Análisis Económico de EE. UU.', 'US Bureau of Economic Analysis')),
    'mig': X('E5:migration-1940-1960', 'Wikipedia: Puerto Ricans'), 'pew': X('E5:pew-2018-net-loss', 'Pew Research Center'),
    'ster': X('E5:sterl-1965', b('Wikipedia: esterilización en Puerto Rico', 'Wikipedia: sterilization in Puerto Rico')), 'sterc': X('E5:sterl-clinics', b('Wikipedia: esterilización en Puerto Rico', 'Wikipedia: sterilization in Puerto Rico')),
    'nat': X('E5:census-natural-change', b('Censo de EE. UU.: estimados 2020-2026', 'US Census Bureau: estimates 2020-2026')),
    'loiza': ('https://www.primerahora.com/noticias/gobierno-politica/notas/nos-estan-desplazando-residentes-de-zonas-donde-proliferan-alquileres-a-corto-plazo-hacen-reclamo/', PH, 'en la Calle Loíza hay aproximadamente unas 3 mil viviendas, de las cuales alrededor de 700 están dedicadas al alquiler a corto plazo'),
    'utu': ('https://wapa.tv/noticias/politica/nos-sentimos-desplazados-alcalde-utuado-confirma-efectos-de-ley-60-en-boricuas/article_18a1d05a-990a-11ee-a9ec-5380956b594d.html', 'WAPA', 'no se consiguen casas ni se consiguen propiedades, pero este inversionismo de personas americanas que vienen aquí sí consiguen'),
    'ayl': ('https://eyboricua.com/ayuda-legal-presenta-su-agenda-2026-ante-un-escenario-de-desplazamiento-y-retrocesos-en-derechos/', 'Ey Boricua', 'Permanecer ya no es una condición garantizada, es una disputa abierta'),
    'gd': (GAO, GN, 'In 2002, the value of its debt was 42 percent of the territory’s GDP, and 67 percent of its GNP'), 'gs': (GAO, GN, 'In fiscal year 2002, it cost Puerto Rico $2.7 billion to service its debt'),
    'gub': (GAO, GN, 'investment companies managed by affiliated companies of these underwriters purchased the securities, packaged them into funds, and marketed the funds to investors residing in Puerto Rico'),
    'g17': (GAO, GN, 'on behalf of PREPA on July 2, 2017'), 'c9': X('E2:chapter-9-1984', 'Wikipedia: Puerto Rican government-debt crisis'),
    'ubs': X('E2:pobs-2008-ubs-funds', CRS), 'hf14': X('E2:gb-2014-go-hedge', CRS), 'hf100': X('E2:hedge-funds-100m', CRS), 'unp': X('E2:unpayable-crs', CRS), 'aud': X('E2:audit-commission-2015', CRS), 'aud17': X('E2:audit-commission-disbanded-2017', CRS),
    'il6': X('E2:board-late-vintage-6b', CRS), 'rec': X('E2:gobond-recovery-2014', CRS), 'cof': X('E2:cofina-2019-exchange', CRS), 'c34': X('E2:central-debt-34-7', CRS), 'frk': X('E2:franklin-2016-crs', CRS), 'prl': X('E2:promesa-law-date', CRS),
    'j70': X('E2:promesa-after-restructuring', JSF), 'j22': X('E2:commonwealth-effective-2022', JSF), 'jhta': X('E2:hta-settles-cw-claims', JSF), 'jpre': X('E2:prepa-post-2023', JSF), 'jpre9': X('E2:prepa-pre-claims-2023', JSF),
    'jp3': X('E2:hta-p3-extinguished', JSF),
    'ob7': X('E3:board-appointed-2016', 'Wikipedia: PROMESA'), 'coste': X('E3:board-opSum', OGP), 'firms': (_F['E3:board-opSum']['src'], OGP, 'Ten firms captured roughly 77% of the $1.48B Title III total'), 'cbo': (_F['E3:board-opSum']['src'], OGP, 'The CBO originally projected PROMESA would'),
    'ivu': X('E3:ivu-7to115', PH), 'may17': X('E3:strike-2017-may1', END), 'esc': X('E3:esc-2018-list', MT), 'esc638': X('E3:esc-2012-2021', MT), 'upr94': X('E3:upr-94', END), 'upr421': X('E3:upr-421', END),
    'par22': X('E3:paro-2022-02-18', PH), 'mae22': X('E3:maestros-2022-02', MT), 'eqf': X('E3:eq-end', END), 'eqh': X('E3:eq-half', END), 'tr25': X('E3:board-dismissal-2025-08-04', 'Wikipedia: PROMESA'), 'inj26': X('E3:board-interdicto', END),
    'mar': X('E5:maria-blackout', 'Wikipedia: Hurricane Maria'), 'lu21': X('E4:luma-start-2021', 'Wikipedia: Luma Energy'), 'gen': X('E4:genera-2023', b('Wikipedia: Autoridad de Energía Eléctrica', 'Wikipedia: PREPA')), 'bl24': X('E1:blackout-2024-12-31', b('Negociado de Energía de Puerto Rico', 'Puerto Rico Energy Bureau')), 'bl25': X('E1:blackout-2025-04-16', 'T&D World'),
    'rate': ('https://www.nbcnews.com/news/us-news/record-electric-rate-goes-effect-puerto-rico-soaring-costs-demands-rcna600972', 'NBC News', 'The new rate of 33.86 cents per kWh far surpasses the average rate of 18.3 cents per kWh for residential customers in the U.S. mainland'), 'sup': X('E4:luma-supreme-transition', PH),
    'cne22': (CNE, 'Centro para una Nueva Economía', 'El último día de ese plazo, el 30 de noviembre de 2022, las partes firmaron una “Carta-Extensión”'),
    'cneill': (CNE, 'Centro para una Nueva Economía', 'la Junta sostiene que devolverle la red a la AEE sería ilegal bajo la ley de Puerto Rico y estaría en contra del plan fiscal'), 'cneno': (CNE, 'Centro para una Nueva Economía', 'LUMA no tiene que devolver lo que cobró'),
    'recon': ('https://www.swissinfo.ch/spa/empresa-el%C3%A9ctrica-en-puerto-rico-solicita-reconsideraci%C3%B3n-judicial-de-cancelar-su-contrato/92503551', 'EFE / Swissinfo', 'También permanece abierta la posibilidad de acudir al Tribunal Supremo de Estados Unidos'),
    'nfe': X('E4:nfe-debt-after-2026', MT), 'utw': X('E4:workers-no-staff-guarantee', PH), 'ut6': X('E4:workers-6000-return', END), 'adj': ('https://www.elnuevodia.com/noticias/locales/notas/casa-pueblo-interconecta-sus-dos-microrredes-solares-en-adjuntas-podemos-construir-un-ecosistema/', END, 'conectó este martes con éxito sus dos microrredes solares desarrolladas en Adjuntas'),
    'sank2': (MIA + 'sankara/1987/july/29.htm', b('Thomas Sankara, discurso sobre la deuda (1987)', 'Thomas Sankara, speech on the debt (1987)'), 'If Burkina Faso stands alone in refusing to pay, I will not be here for the next conference'),
    'sankw': (W + 'Thomas_Sankara', 'Wikipedia: Thomas Sankara', 'from 1983 until his assassination in 1987'),
    'suit': X('E4:luma-lawsuit-dec2025', MT),
    'pipg': ('https://noticel.com/en/noticias/20260820/pip-radica-medidas-para-cancelar-contrato-de-genera-e-investigar-futuro-de-aes/', 'NotiCel', 'radicaron el jueves dos medidas para ordenar la terminación del contrato de Genera PR'),
    'cap31': (MIA + 'marx/works/1867-c1/ch31.htm', 'Marx, El capital I (1867)', 'The only part of the so-called national wealth that actually enters into the collective possessions of modern peoples is their national debt'),
    'cap25': (MIA + 'marx/works/1867-c1/ch25.htm', 'Marx, El capital I (1867)', 'It forms a disposable industrial reserve army, that belongs to capital quite as absolutely as if the latter had bred it at its own cost'),
    'imp4': (MIA + 'lenin/works/1916/imp-hsc/ch04.htm', b('Lenin, El imperialismo (1916)', 'Lenin, Imperialism (1916)'), 'Typical of the latest stage of capitalism, when monopolies rule, is the export of capital'),
    'eng72': (MIA + 'marx/works/1872/housing-question/ch01.htm', b('Engels, El problema de la vivienda (1872)', 'Engels, The Housing Question (1872)'), 'In order to make an end of this housing shortage there is only one means: to abolish altogether the exploitation and oppression of the working class by the ruling class'),
    'sank': (MIA + 'sankara/1987/july/29.htm', b('Thomas Sankara, discurso sobre la deuda (1987)', 'Thomas Sankara, speech on the debt (1987)'), 'Debt cannot be repaid, first because if we don'),
}

# what each measure of the map says: one plain sentence, and what the figure leaves out
MEASURE = {
    'poverty': (b('Personas con ingresos por debajo del nivel de pobreza de Estados Unidos.', 'People with income below the US poverty line.'), ['acs']),
    'childpov': (b('Menores de 18 años que viven por debajo del nivel de pobreza.', 'Children under 18 living below the poverty line.'), ['acs']),
    'income': (b('Ingreso anual del hogar que queda justo en el medio: la mitad gana menos.', 'Yearly income of the household right in the middle: half earn less.'), ['acs']),
    'gini': (b('Índice de Gini del ingreso de los hogares: 0 sería igualdad total; 100, que un solo hogar se lo lleva todo.', 'Gini index of household income: 0 would be full equality; 100, one household takes everything.'), ['acs']),
    'food': (b('Hogares que recibieron asistencia nutricional (PAN) en los últimos 12 meses.', 'Households that received food assistance (NAP) in the last 12 months.'), ['acs']),
    'work': (b('Personas de 16 años o más que trabajan o buscan trabajo.', 'People aged 16 or over who work or are looking for work.'), ['acs']),
    'unemp': (b('Personas sin trabajo que lo buscan, de cada 100 en la fuerza laboral.', 'People out of work and looking, per 100 in the labour force.'), ['acs']),
    'pop': (b('Cambio en la población desde el conteo anterior. Rojo: perdió gente. Azul: ganó.', 'Change in population since the count before. Red: lost people. Blue: gained.'), ['popest', 'cph', 'c60', 'wmun']),
    'age': (b('Edad que divide a la población en dos mitades iguales.', 'The age that splits the population into two equal halves.'), ['acs']),
    'vacant': (b('Viviendas donde no vivía nadie de forma permanente al hacerse la encuesta.', 'Homes with nobody living in them permanently at the time of the survey.'), ['acs']),
    'season': (b('Viviendas vacías reservadas para temporada, recreo o uso ocasional, de cada 100 viviendas. El Censo no cuenta aparte los alquileres por plataformas como Airbnb.', 'Vacant homes kept for seasonal, recreational or occasional use, per 100 homes. The Census does not count lettings through platforms such as Airbnb separately.'), ['acs']),
    'rent': (b('Renta mensual bruta mediana, con servicios.', 'Median monthly gross rent, utilities included.'), ['acs']),
    'burden': (b('Hogares inquilinos que gastan el 30% o más de su ingreso en la renta.', 'Renting households that spend 30% or more of their income on rent.'), ['acs']),
    'tax': (b('Contribuciones que las fábricas con decreto reportaron como exentas (Leyes 73 y 83, y sus antecesoras). El informe del gobierno solo nombra los diez municipios con las cantidades más altas. Sobre dónde viven las personas inversionistas (Ley 22) no publica nada por municipio.', 'Taxes that factories holding a decree reported as exempt (Laws 73 and 83 and those before them). The government’s report names only the ten municipalities with the highest amounts. It publishes nothing by municipality on where individual investors (Law 22) live.'), ['ddmf']),
    'out': (b('Horas sin luz que tuvo en promedio cada cliente en el año fiscal (julio a junio). LUMA solo informa por distrito: todos los municipios de un distrito llevan la misma cifra. No cuenta los días de eventos mayores, las interrupciones planificadas ni las que causa la generación, así que lo vivido fue peor.', 'Hours without power for the average customer in the fiscal year (July to June). LUMA reports by district only: every municipality of a district carries the same figure. It leaves out major event days, planned interruptions and those caused by generation, so what people lived through was worse.'), ['lumae', 'lmap', 'excl']),
}

TIMELINE = [   # (date, kind, text, sources); kinds: deuda, junta, recorte, luz, lucha
    ('1984', 'deuda', b('El Congreso le prohíbe a Puerto Rico acogerse a la quiebra del Capítulo 9.', 'Congress bars Puerto Rico from Chapter 9 bankruptcy.'), ['c9']),
    ('2006', 'deuda', b('Termina la Sección 936, que dejaba a las empresas de EE. UU. llevarse sus ganancias sin pagar contribuciones federales.', 'Section 936 ends; it had let US companies take their profits home free of federal tax.'), ['s936', 's936e']),
    ('2008', 'deuda', b('Se emiten bonos para tapar el hueco de las pensiones. Fondos de la propia UBS compran el 41% de la primera emisión.', 'Bonds are sold to plug the pension gap. UBS’s own funds buy 41% of the first issue.'), ['ubs']),
    ('2014-03', 'deuda', b('Un mes después de que la deuda cae a «chatarra», el gobierno vende $3,500 millones en bonos a fondos de cobertura.', 'A month after the debt is cut to “junk”, the government sells $3.5 billion in bonds to hedge funds.'), ['hf14']),
    ('2015-05', 'recorte', b('El impuesto sobre ventas sube de 7% a 11.5%.', 'The sales tax goes from 7% to 11.5%.'), ['ivu']),
    ('2015-06', 'deuda', b('El gobernador García Padilla dice que la deuda es impagable.', 'Governor García Padilla calls the debt unpayable.'), ['unp']),
    ('2015-07', 'lucha', b('Una ley crea una comisión para auditar la deuda. El gobernador Rosselló la elimina en 2017.', 'A law creates a commission to audit the debt. Governor Rosselló abolishes it in 2017.'), ['aud', 'aud17']),
    ('2016-06', 'junta', b('El Tribunal Supremo de EE. UU. anula la ley local de quiebra. El 30 de junio PROMESA se convierte en ley.', 'The US Supreme Court strikes down the local bankruptcy law. On 30 June PROMESA becomes law.'), ['frk', 'prl']),
    ('2016-08', 'junta', b('Barack Obama nombra a los siete miembros de la Junta.', 'Barack Obama appoints the seven members of the board.'), ['ob7']),
    ('2017-05', 'lucha', b('Paro nacional del 1 de mayo contra la austeridad.', 'National strike on 1 May against austerity.'), ['may17']),
    ('2017-07', 'luz', b('La Junta lleva a la Autoridad de Energía Eléctrica a la quiebra.', 'The board takes the public power company, PREPA, into bankruptcy.'), ['g17']),
    ('2017-09', 'luz', b('El huracán María causa el peor apagón en la historia de Estados Unidos: dura meses.', 'Hurricane María causes the worst blackout in US history: it lasts months.'), ['mar']),
    ('2018-04', 'recorte', b('El Departamento de Educación publica una lista de 283 escuelas para cerrar.', 'The Department of Education publishes a list of 283 schools to close.'), ['esc']),
    ('2019-01', 'deuda', b('La propia Junta impugna $6,000 millones en bonos: alega que violan el límite de deuda de la constitución.', 'The board itself challenges $6 billion in bonds, alleging they broke the constitution’s debt limit.'), ['il6']),
    ('2019-02', 'deuda', b('Los bonos de COFINA, que se pagan con el impuesto sobre ventas, se cambian: $17,600 millones por $12,000 millones.', 'The COFINA bonds, paid out of the sales tax, are swapped: $17.6 billion for $12 billion.'), ['cof']),
    ('2021-05', 'lucha', b('La junta de gobierno de la UPR aprueba un presupuesto sin el recorte de $94 millones que quería la Junta.', 'The governing board of the University of Puerto Rico passes a budget without the $94 million cut the board wanted.'), ['upr94']),
    ('2021-06', 'luz', b('LUMA toma el control de la red eléctrica.', 'LUMA takes over the power grid.'), ['lu21']),
    ('2022-02', 'lucha', b('Maestras, maestros y empleados públicos paran por salario y retiro digno.', 'Teachers and public workers stop work for wages and a decent pension.'), ['mae22', 'par22']),
    ('2022-03', 'deuda', b('Entra en vigor el plan de deuda del gobierno central: de $34,000 millones a $7,400 millones, según el gobernador Pierluisi.', 'The central government’s debt plan takes effect: from $34 billion to $7.4 billion, according to Governor Pierluisi.'), ['j22', 'c34']),
    ('2022-11', 'luz', b('En el último día del plazo, una carta alarga el contrato de LUMA sin fecha límite.', 'On the last day of the term a letter extends LUMA’s contract with no end date.'), ['cne22']),
    ('2023', 'luz', b('Genera PR, de New Fortress Energy, firma por diez años para operar las plantas públicas.', 'Genera PR, owned by New Fortress Energy, signs for ten years to run the public power plants.'), ['gen']),
    ('2023-12', 'recorte', b('Los peajes pasan a manos privadas y con ese dinero se paga lo que quedaba de la deuda de Carreteras.', 'The toll roads go into private hands, and the money pays off what was left of the highway authority’s debt.'), ['jp3']),
    ('2024-06', 'recorte', b('Desaparece el Fondo de Equiparación; casi la mitad de los municipios pierde una fuente sustancial de ingresos.', 'The Equalisation Fund ends; almost half the municipalities lose a substantial source of income.'), ['eqf', 'eqh']),
    ('2024-12-31', 'luz', b('Apagón de fin de año: 1.3 millones de clientes sin luz.', 'New Year’s Eve blackout: 1.3 million customers without power.'), ['bl24']),
    ('2025-04-16', 'luz', b('Otro apagón general: 1.4 millones de clientes sin luz y 328,000 sin agua.', 'Another island-wide blackout: 1.4 million customers without power and 328,000 without water.'), ['bl25']),
    ('2025-08', 'junta', b('Trump despide a miembros de la Junta. Un tribunal federal lo frena y en 2026 hace permanente la orden.', 'Trump dismisses board members. A federal court stops it and in 2026 makes the order permanent.'), ['tr25', 'inj26']),
    ('2026-03', 'deuda', b('La Ley 38 extiende hasta 2055 los privilegios contributivos para inversionistas; quienes lleguen en adelante pagarán 4%.', 'Law 38 extends the tax privileges for investors to 2055; those who come from now on will pay 4%.'), ['l38y', 'l38']),
    ('2026-06', 'junta', b('La Junta certifica el presupuesto de 2027: $33,600 millones.', 'The board certifies the 2027 budget: $33.6 billion.'), ['fy27']),
    ('2026-10', 'luz', b('La luz residencial llega a 33.86 centavos el kilovatio-hora, un récord. El promedio en EE. UU. es 18.3.', 'Household electricity reaches 33.86 cents per kilowatt-hour, a record. The US average is 18.3.'), ['rate']),
    ('2026-11-25', 'luz', b('El Tribunal Supremo de Puerto Rico anula, 5 a 4, la extensión del contrato de LUMA y ordena una transición de un año. LUMA pidió reconsideración.', 'Puerto Rico’s Supreme Court voids the extension of LUMA’s contract, 5 to 4, and orders a one-year transition. LUMA has asked it to reconsider.'), ['sup', 'recon']),
]

CHARTS = {   # numbers of the charts in "Junta y deuda", $ millions unless said
    'cost': {'title': b('Lo que cuesta la Junta', 'What the board costs'), 'text': b('Costo de PROMESA hasta el año fiscal 2025. Al aprobarse la ley, la oficina de presupuesto del Congreso calculó $370 millones en diez años.', 'Cost of PROMESA up to fiscal year 2025. When the law was passed, the budget office of Congress estimated $370 million over ten years.'), 'big': b('$1,975 millones', '$1.975 billion'),
             'bars': [[b('Lo calculado en 2016', 'Estimated in 2016'), 370], [b('Lo gastado', 'Spent'), 1975]], 'src': ['coste', 'cbo']},
    'firms': {'title': b('Quién cobró por la quiebra', 'Who was paid for the bankruptcy'), 'text': b('Honorarios de los casos de quiebra. Diez firmas se llevaron cerca del 77%.', 'Fees in the bankruptcy cases. Ten firms took about 77%.'), 'bars': [['Proskauer Rose', 342.3], ['McKinsey', 150.6], ['Ernst & Young', 87.1]], 'src': ['firms']},
    'debt': {'title': b('La deuda alcanzó a la economía', 'Debt caught up with the economy'), 'text': b('Deuda pública como porcentaje del producto nacional bruto. En los mismos años el pago anual de la deuda subió de $2,700 a $5,000 millones.', 'Public debt as a percentage of gross national product. In the same years the yearly debt payment rose from $2.7 to $5 billion.'), 'unit': '%', 'bars': [['2002', 67], ['2014', 99]], 'src': ['gd', 'gs']},
    'cuts': {'title': b('Qué quedó después de la quiebra', 'What was left after the bankruptcy'), 'text': b('Deuda antes y después de cada arreglo. La de la Autoridad de Energía Eléctrica sigue en el tribunal: la segunda cifra es la propuesta de la Junta.', 'Debt before and after each deal. PREPA’s is still in court: the second figure is the board’s offer.'),
             'pairs': [[b('Gobierno central', 'Central government'), 34000, 7400], ['COFINA', 17600, 12000], [b('Carreteras', 'Highways'), 6000, 1000], [b('Energía Eléctrica', 'PREPA (electricity)'), 9000, 2600]], 'src': ['c34', 'cof', 'jhta', 'jpre9', 'jpre']},
    'law22': {'title': b('Lo que declararon los inversionistas de la Ley 22', 'What the Law 22 investors declared'), 'text': b('Año contributivo 2024, 2,833 informes. De $17,860 millones de ingreso, el 91.7% estuvo exento. La mediana de su ingreso fue $383,985; la de un hogar en Puerto Rico es $26,297.', 'Tax year 2024, 2,833 reports. Of $17.86 billion in income, 91.7% was exempt. Their median income was $383,985; that of a household in Puerto Rico is $26,297.'),
              'bars': [[b('Ingreso exento', 'Exempt income'), 16390], [b('Ingreso no exento', 'Income not exempt'), 1470]], 'src': ['ddii', 'ddn', 'ddmed', 'acs']},
}

EXPLAIN = {
    'econ': [
        (b('¿Por qué se compara con Misisipi?', 'Why compare with Mississippi?'), b('Es uno de los estados más pobres de Estados Unidos. Aun así, su pobreza es menos de la mitad de la de Puerto Rico.', 'It is one of the poorest states of the United States. Even so, its poverty is less than half that of Puerto Rico.'), ['acs']),
        (b('¿Qué fue Manos a la Obra?', 'What was Operation Bootstrap?'), b('El plan de industrialización que empezó en 1947: diez años sin contribuciones para el capital privado y extranjero. Mientras llegaban las fábricas se iba la gente. Entre 1940 y 1960 la población puertorriqueña en Estados Unidos pasó de 69,967 a 892,513 personas.', 'The industrialisation plan begun in 1947: ten years free of tax for private and foreign capital. While the factories came, the people left. Between 1940 and 1960 the Puerto Rican population in the United States went from 69,967 to 892,513.'), ['boot', 'mig']),
        (b('¿Por qué hoy baja la población?', 'Why is the population falling today?'), b('Por dos razones: la emigración y que mueren más personas de las que nacen, todos los años desde 2020. Solo de 2017 a 2018, con María de por medio, se fueron 123,000 personas más de las que llegaron.', 'For two reasons: emigration, and more people dying than being born, every year since 2020. From 2017 to 2018 alone, with María in between, 123,000 more people left than arrived.'), ['nat', 'pew']),
        (b('¿Qué fue «la operación»?', 'What was “la operación”?'), b('La esterilización masiva de mujeres. El gobierno abrió 160 clínicas y hospitales, sobre todo para esterilizar. En 1965 el 34% de las mujeres en edad fértil estaba esterilizada.', 'The mass sterilisation of women. The government opened 160 clinics and hospitals, above all to sterilise. By 1965, 34% of women of childbearing age had been sterilised.'), ['sterc', 'ster']),
        (b('¿Qué es el margen de error?', 'What is the margin of error?'), b('Las cifras del Censo salen de una encuesta. El «±» dice cuánto puede variar el valor real. En municipios pequeños, como Culebra o Maricao, puede ser grande.', 'The Census figures come from a survey. The “±” says how far the true value may lie from it. In small municipalities such as Culebra or Maricao it can be large.'), ['acs']),
    ],
    'tax': [
        (b('¿Qué son la Ley 60 y la Ley 22?', 'What are Law 60 and Law 22?'), b('La Ley 60 de 2019 reunió en un código los privilegios contributivos, entre ellos los de la Ley 22 de 2012 para gente rica que se muda a la isla: cero por ciento sobre dividendos, intereses y ganancias de capital. De 2020 a 2024 el gobierno aprobó 3,296 de esos decretos. La Ley 38 de 2026 sube la tasa a 4% para quien llegue en adelante y extiende el programa hasta 2055.', 'Law 60 of 2019 gathered the tax privileges in one code, among them those of Law 22 of 2012 for wealthy people who move to the island: zero per cent on dividends, interest and capital gains. From 2020 to 2024 the government approved 3,296 of those decrees. Law 38 of 2026 raises the rate to 4% for those who come from now on and extends the programme to 2055.'), ['ddec22', 'l38', 'l38y']),
        (b('¿Alguien fiscaliza?', 'Does anybody check?'), b('Las auditorías de 2025 hallaron incumplimiento en el 22% de los inversionistas y el 14% de las empresas de exportación de servicios revisados.', 'The audits of 2025 found breaches in 22% of the investors and 14% of the service export firms examined.'), ['ddaud']),
    ],
    'out': [
        (b('¿Hay cifras por municipio?', 'Are there figures by municipality?'), b('No las encontramos. LUMA entrega al Negociado de Energía cada interrupción desde julio de 2021 con su distrito, pero sin el municipio.', 'We found none. LUMA files every interruption since July 2021 with the Energy Bureau, each with its district but not its municipality.'), ['lumae']),
        (b('¿Cuánto fue contándolo todo?', 'How much was it, counting everything?'), b('En 2024 cada cliente pasó en promedio más de 73 horas sin luz, 43 de ellas por eventos mayores.', 'In 2024 the average customer went more than 73 hours without power, 43 of them because of major events.'), ['eia73']),
    ],
    'debt': [
        (b('¿Quién hizo la deuda?', 'Who made the debt?'), b('El gobierno tomó prestado durante años para cubrir déficits. Los bancos ganaban en cada vuelta: firmas de la isla vendían los bonos y fondos de sus propias afiliadas los compraban y los revendían a residentes de Puerto Rico.', 'The government borrowed for years to cover deficits. The banks earned at every turn: firms on the island sold the bonds, and funds run by their own affiliates bought them and sold them on to residents of Puerto Rico.'), ['gub']),
        (b('¿Se investigó si era legal?', 'Was its legality ever tested?'), b('En 2019 la Junta impugnó $6,000 millones por violar el límite constitucional. Después negoció: los bonos de 2014 vendidos a fondos de cobertura recuperaron un 83%, según un estimado independiente.', 'In 2019 the board challenged $6 billion for breaking the constitutional limit. Then it negotiated: the 2014 bonds sold to hedge funds got back 83%, by an outside estimate.'), ['il6', 'rec']),
        (b('¿Cuántas escuelas cerraron?', 'How many schools closed?'), b('El Departamento de Educación contó 638 escuelas públicas cerradas entre agosto de 2012 y mayo de 2021.', 'The Department of Education counted 638 public schools closed between August 2012 and May 2021.'), ['esc638']),
    ],
}

CMT = {
    'econ': b("""El 40.5% de la gente en Puerto Rico vive en la pobreza, más del doble que en Misisipi. Entre los menores es más de la mitad {acs}. No es mala suerte ni falta de ganas. Es lo que produce una colonia que lleva casi ochenta años organizada para que gane el capital de afuera.

El modelo se estrenó en 1947: diez años sin contribuciones a quien pusiera una fábrica {boot}. A la vez cientos de miles de personas tuvieron que irse {mig}, y el gobierno abría clínicas para esterilizar mujeres {sterc}. Marx explicó que el capital necesita una población sobrante, siempre disponible, como si la hubiera criado él mismo {cap25}. A Puerto Rico lo usaron para eso: mano de obra barata aquí y mano de obra barata en Nueva York.

La riqueza se produce, pero no se queda. El producto nacional es como dos terceras partes del producto interno {gnp}: cerca de un tercio de lo que se produce en la isla termina en manos de dueños de afuera. Lenin vio en la exportación de capital la marca del imperialismo {imp4}. Aquí se ve desde la carretera, en cada farmacéutica.

La vivienda sigue la misma regla. Hay casas vacías en todos los municipios, y la gente no encuentra dónde vivir. En la calle Loíza, denunció su comunidad, unas 700 de 3,000 viviendas se alquilan por noches {loiza}. Engels lo dijo sin rodeos: la escasez de vivienda se acaba cuando se acaba la explotación {eng72}. Mientras tanto se pelea por cada casa. «Permanecer es una disputa abierta», dice Ayuda Legal {ayl}.

Exigimos salario digno y sindicato en cada taller, control de rentas, las casas vacías para quien las necesita y la riqueza de la isla en manos de quienes la producen. Nada de eso lo va a regalar una legislatura. Se organiza en el trabajo y en el barrio.""",
              """In Puerto Rico 40.5% of the people live in poverty, more than double the rate in Mississippi. Among children it is more than half {acs}. This is not bad luck or lack of effort. It is what a colony produces after almost eighty years organised for the profit of outside capital.

The model opened in 1947: ten years free of tax for whoever set up a factory {boot}. At the same time hundreds of thousands of people had to leave {mig}, and the government was opening clinics to sterilise women {sterc}. Marx explained that capital needs a surplus population, always at hand, as if it had bred it itself {cap25}. That is what Puerto Rico was used for: cheap labour here and cheap labour in New York.

The wealth is produced, but it does not stay. National product is about two thirds of domestic product {gnp}: around a third of what is produced on the island ends up with owners elsewhere. Lenin saw the export of capital as the mark of imperialism {imp4}. Here you can see it from the road, in every pharmaceutical plant.

Housing follows the same rule. There are empty homes in every municipality, and people cannot find a place to live. On Calle Loíza, its community protested, some 700 of 3,000 homes are let by the night {loiza}. Engels said it bluntly: the housing shortage ends when exploitation ends {eng72}. Until then every home is a fight. “Staying is an open dispute”, says Ayuda Legal {ayl}.

We demand a living wage and a union in every workplace, rent control, the empty homes for those who need them, and the island’s wealth in the hands of those who produce it. No legislature will hand that over. It is organised at work and in the neighbourhood."""),
    'tax': b("""Las fábricas con decreto reportaron $20,290 millones en contribuciones exentas para 2024 {dd20}. El presupuesto entero que la Junta le aprobó a Puerto Rico para 2027, fondos federales incluidos, es de $33,600 millones {fy27}. A la universidad pública le quitaron $421 millones entre 2017 y 2025 {upr421}. Dinero hay. Lo que pasa es que hay una clase que no paga.

Lo mismo con los millonarios que llegan por la Ley 22. En 2024 declararon $17,860 millones y el 91.7% estuvo exento {ddii}. Una enfermera de Bayamón paga contribuciones sobre su salario; ellos no las pagan sobre sus ganancias. Hasta un alcalde del PNP, el de Utuado, reconoció que su gente no consigue casa y los inversionistas sí {utu}.

El problema no es dónde nació quien se muda. El problema es un sistema colonial que subasta la isla y unos políticos de aquí que hacen de corredores. En marzo Jenniffer González firmó la extensión hasta 2055 y anunció como cosa grande que los nuevos pagarán un 4% {l38y}. Hasta 2055: otra generación entera hipotecada.

Llevan casi ochenta años diciendo que sin privilegios no hay empleos {boot}. Los privilegios siguieron y la pobreza también. Exigimos abolir todos los decretos, los de las farmacéuticas y los de los millonarios, cobrar lo que se debe y poner la producción de medicinas en manos públicas, dirigida por quienes la hacen. Si una empresa amenaza con irse, que se vaya: las plantas, los equipos y el conocimiento de sus trabajadores se quedan.""",
             """Factories holding decrees reported $20.29 billion in exempted taxes for 2024 {dd20}. The whole budget the board approved for Puerto Rico for 2027, federal funds included, is $33.6 billion {fy27}. The public university lost $421 million between 2017 and 2025 {upr421}. There is money. There is also a class that does not pay.

The same goes for the millionaires who come for Law 22. In 2024 they declared $17.86 billion, and 91.7% of it was exempt {ddii}. A nurse in Bayamón pays tax on every pay cheque; the investors pay none on their gains. Even a PNP mayor, that of Utuado, admitted that people there cannot find a home while the investors can {utu}.

The problem is not where somebody who moves here was born. The problem is a colonial system that auctions off the island, and local politicians who act as its brokers. In March Jenniffer González signed the extension to 2055 and announced, as if it were a great thing, that newcomers will pay 4% {l38y}. Until 2055: one more whole generation mortgaged.

For almost eighty years they have said that without privileges there are no jobs {boot}. The privileges stayed, and so did the poverty. We demand the end of every decree, those of the drug companies and those of the millionaires, collection of what is owed, and the production of medicines in public hands, run by those who do the work. If a company threatens to leave, let it: the plants, the machines and the knowledge of their workers stay."""),
    'debt': b("""Nadie le preguntó al pueblo si quería esta deuda. El gobierno la tomó, los bancos la vendieron y fondos de sus propias afiliadas la compraron y la revendieron aquí mismo {gub}. En 2014, con los bonos ya en «chatarra», los fondos de cobertura compraron $3,500 millones {hf14}. Después la cuenta le llegó a quien nunca vio un centavo: 11.5% de impuesto en cada compra {ivu}, cientos de escuelas cerradas {esc638}, la universidad recortada {upr421}.

Marx escribió que la deuda es la única parte de la riqueza nacional que de verdad pertenece al pueblo {cap31}. En una colonia ni siquiera hace falta que el pueblo la haya votado.

La propia Junta impugnó $6,000 millones de esos bonos por violar la constitución {il6}. Luego se sentó a negociarlos. La comisión que iba a auditar toda la deuda ya la había eliminado Ricardo Rosselló {aud17}. Y PROMESA ha costado $1,975 millones, con Proskauer y McKinsey a la cabeza de la fila para cobrar {coste}.

Que la Junta haya bajado la deuda no la hace aliada. La bajó hasta donde se pudiera seguir pagando. Thomas Sankara lo dijo ante toda África en 1987: si no pagamos, los prestamistas no se mueren; si pagamos, nos morimos nosotros {sank}. Y avisó: si Burkina Faso se niega sola, yo no estaré en la próxima conferencia {sank2}. Lo asesinaron ese octubre {sankw}. Su idea sigue viva y vale para Puerto Rico: a la deuda se le planta cara en conjunto.

Hay de dónde agarrarse: el paro del 1 de mayo de 2017 {may17} y el magisterio que salió de las escuelas en 2022 {mae22}. Exigimos cancelar toda la deuda, abolir la Junta y devolver las escuelas, las pensiones y la universidad. Eso no lo decide un tribunal de quiebras. Lo decide la gente organizada cuando se niega a pagar.""",
              """Nobody asked the people whether they wanted this debt. The government took it on, the banks sold it, and funds run by their own affiliates bought it and sold it on right here {gub}. In 2014, with the bonds already “junk”, hedge funds bought $3.5 billion of them {hf14}. Then the bill went to those who never saw a cent: 11.5% tax on every purchase {ivu}, hundreds of schools closed {esc638}, the university cut {upr421}.

Marx wrote that the debt is the only part of the national wealth that truly belongs to the people {cap31}. In a colony the people need not even have voted for it.

The board itself challenged $6 billion of those bonds for breaking the constitution {il6}. Then it sat down to negotiate over them. The commission that was to audit the whole debt had already been abolished by Ricardo Rosselló {aud17}. And PROMESA has cost $1.975 billion, with Proskauer and McKinsey at the head of the queue to be paid {coste}.

That the board brought the debt down does not make it an ally. It brought it down to where it could go on being paid. Thomas Sankara said it before all of Africa in 1987: if we don’t pay, the lenders will not die; if we pay, we will {sank}. And he warned: if Burkina Faso refuses alone, I will not be here for the next conference {sank2}. He was assassinated that October {sankw}. His idea is alive, and it holds for Puerto Rico: debt is faced down together.

There is something to build on: the strike of 1 May 2017 {may17} and the teachers who walked out of the schools in 2022 {mae22}. We demand that the whole debt be cancelled, the board abolished, and the schools, pensions and university given back. A bankruptcy court does not decide that. Organised people decide it, when they refuse to pay."""),
    'light': b("""El Tribunal Supremo de Puerto Rico anuló en noviembre la extensión del contrato de LUMA {sup}. El pleito lo llevó el gobierno {suit}, empujado por años de protesta en la calle. Es una victoria, y no es todavía la salida. LUMA sigue operando la red, pidió reconsideración {recon} y no tiene que devolver lo que cobró {cneno}. Genera seguía en las plantas en agosto, cuando el PIP radicó medidas para terminar su contrato {pipg}.

El balance de la privatización está en las cifras de la propia empresa: en su primer año completo cada cliente pasó 26 horas sin luz; en 2023 bajaron a 20 y en 2026 ya iban por casi 28 {lumae}, y eso sin contar huracanes, apagones por falta de generación ni cortes planificados {excl}. En octubre la luz llegó a 33.86 centavos el kilovatio-hora, un récord {rate}. Menos luz, más cara, y un contrato que ni siquiera obligaba a conservar la plantilla de la Autoridad {utw}.

Ahora viene la trampa. La Junta sostiene que devolverle la red a la Autoridad de Energía Eléctrica sería ilegal {cneill}. El peligro es cambiar un LUMA por otro. Genera no es mejor: su empresa matriz acordó entregarles el 65% de sí misma a sus acreedores {nfe}.

Tampoco se trata de volver a la Autoridad de antes, endeudada y repartida entre los políticos de turno. La red tiene que ser pública y dirigirla quienes la levantan y quienes la usan: celadores, trabajadoras de planta y comunidades, con cargos revocables y libros abiertos. Empleados y jubilados de la Autoridad ya propusieron un nuevo ente público al que regresarían unos 6,000 extrabajadores {ut6}. En Adjuntas Casa Pueblo ya conectó sus dos microrredes solares {adj}.

Exigimos que LUMA salga ya, que Genera salga con ella, que vuelvan los trabajadores con su convenio y que ni un centavo de la factura vaya a los bonistas.""",
              """In November Puerto Rico’s Supreme Court voided the extension of LUMA’s contract {sup}. The government brought the case {suit}, pushed by years of protest in the street. It is a victory, and it is not yet the way out. LUMA still runs the grid, has asked the court to reconsider {recon} and does not have to give back what it was paid {cneno}. Genera was still in the plants in August, when the PIP filed measures to end its contract {pipg}.

The record of privatisation is in the company’s own figures: in its first full year each customer went 26 hours without power; in 2023 it fell to 20, and by 2026 it was almost 28 {lumae}, and that is without counting hurricanes, blackouts from lack of generation or planned cuts {excl}. In October electricity reached 33.86 cents per kilowatt-hour, a record {rate}. Less power, at a higher price, and a contract that did not even oblige it to keep the public company’s workforce {utw}.

Now comes the trap. The board maintains that giving the grid back to PREPA would be illegal {cneill}. The danger is swapping one LUMA for another. Genera is no better: its parent company agreed to hand 65% of itself to its creditors {nfe}.

Nor is this about going back to the old PREPA, in debt and shared out among the politicians of the day. The grid has to be public and run by those who keep it up and those who use it: line workers, plant workers and communities, with posts that can be revoked and open books. PREPA workers and retirees have already proposed a new public body to which some 6,000 former workers would return {ut6}. In Adjuntas, Casa Pueblo has already linked its two solar microgrids {adj}.

We demand that LUMA leave now, that Genera leave with it, that the workers come back with their union contract, and that not one cent of the bill go to the bondholders."""),
}
