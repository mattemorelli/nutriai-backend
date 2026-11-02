# Revisione Italia — decisioni approvate, PARTE 2E

Fonte: decisioni di Matteo del 2 novembre 2026, applicate alle 288 righe di banco/revisione-italia.md e alla fotografia 2D conservata. Questo elenco è preparato prima di qualunque scrittura nel database.

**110 ITALIA + 20 TOGLI IT + 158 NEUTRO = 288 azioni finali, una per piatto, nessuna riga esclusa o duplicata.** Fra i 158 neutri, 30 profili diventano neutro e 128 lo sono già; questi ultimi non ricevono una UPDATE di classificazione. Le 12 correzioni di ricetta sono comprese nelle destinazioni, non sono 12 ulteriori piatti.

Verifica dei gruppi DUBBI: 12 correzioni + 29 dolci con profilo NULL + 16 cereali + 4 esclusioni + 3 neutri = 64; insiemi disgiunti e copertura completa. Le righe 004 e 033, eccezioni dei NON ITALIANO, restano in Italia con profilo neutro.

ITALIA cambia solo paese; TOGLI IT rimuove solo it da mercati; NEUTRO mantiene il paese generico e imposta profilo=neutro soltanto se necessario. Le correzioni e le modifiche di ruolo approvate sono annotate nella stessa azione finale. Nessuna nuova regola di soglia, gruppo alimentare o cucina.

Controlli preliminari: nelle righe 080 e 156 il food_id è rape_it, con name_en Turnip greens, distinto dalle barbabietole. Il tipo di ruolo_primario è text, senza enum/check restrittivo sui ruoli; verdura è già presente nei contorni. Dishes non contiene campi di nutrienti salvati: vengono calcolati dagli ingredienti tramite arricchisciPiattiDaCache, genera.js:1013–1033. Le tre righe di olio da rimuovere hanno food_id 171413 e 10 g ciascuna.

| Riga | dish_id | Nome nella fotografia 2D | Azione finale |
|---:|---|---|---|
| 001 | c4000001-0000-0000-0000-000000000005 | Avena con mirtilli | NEUTRO (profilo già neutro: invariato) |
| 002 | a4900001-0000-0000-0000-000000000007 | Caffè con pane e marmellata | ITALIA |
| 003 | d1000001-0000-0000-0000-000000000007 | Cereali con latte di mandorla | NEUTRO (profilo già neutro: invariato) |
| 004 | d1000001-0000-0000-0000-000000000008 | Cereali con latte di soia | NEUTRO (profilo già neutro: invariato) |
| 005 | c0000001-0000-0000-0000-000000000007 | Cereali con latte e kiwi | NEUTRO (profilo già neutro: invariato); rimuovi solo olio 171413, 10 g |
| 006 | f4000001-0000-0000-0000-000000000003 | Cornflakes con latte e mandorle | NEUTRO (profilo già neutro: invariato) |
| 007 | b4a00001-0000-0000-0000-000000000004 | Cornflakes con pesche | NEUTRO (profilo già neutro: invariato) |
| 008 | a4900001-0000-0000-0000-000000000003 | Cornflakes con uva | NEUTRO (profilo già neutro: invariato) |
| 009 | f4000001-0000-0000-0000-000000000009 | Cornflakes con yogurt e kiwi | NEUTRO (profilo già neutro: invariato) |
| 010 | d1000001-0000-0000-0000-000000000011 | Crepes di farina di riso | TOGLI IT |
| 011 | c0000001-0000-0000-0000-000000000002 | Fette biscottate con marmellata | ITALIA; rimuovi solo olio 171413, 10 g |
| 012 | b4a00001-0000-0000-0000-000000000006 | Fette biscottate con prugne | ITALIA |
| 013 | b4a00001-0000-0000-0000-000000000009 | Latte con savoiardi e albicocche | ITALIA |
| 014 | c0000001-0000-0000-0000-000000000003 | Latte e cacao con pane | ITALIA; rimuovi solo olio 171413, 10 g |
| 015 | b4a00001-0000-0000-0000-000000000002 | Pane con albicocche | NEUTRO (profilo già neutro: invariato) |
| 016 | b4a00001-0000-0000-0000-000000000005 | Pane con crema e albicocche | NEUTRO (profilo già neutro: invariato); rinomina IT/EN: Pane con marmellata e albicocche / Bread with jam and apricots |
| 017 | c0000001-0000-0000-0000-000000000008 | Pane con mela e cannella | NEUTRO (profilo già neutro: invariato) |
| 018 | c4000001-0000-0000-0000-000000000006 | Pane con miele e noci | NEUTRO (profilo già neutro: invariato) |
| 019 | c4000001-0000-0000-0000-000000000008 | Pane integrale con marmellata | ITALIA |
| 020 | f4000001-0000-0000-0000-000000000008 | Pane tostato con mandorle e banana | NEUTRO (profilo già neutro: invariato) |
| 021 | b4a00001-0000-0000-0000-000000000012 | Pane tostato con prugne e mandorle | NEUTRO (profilo già neutro: invariato) |
| 022 | c4000001-0000-0000-0000-000000000015 | Succo darancia con pane | NEUTRO (profilo già neutro: invariato) |
| 023 | c0000001-0000-0000-0000-000000000004 | Uova strapazzate con pane | NEUTRO (profilo già neutro: invariato) |
| 024 | f4000001-0000-0000-0000-000000000002 | Yogurt con banana e cacao | NEUTRO (profilo già neutro: invariato) |
| 025 | a4900001-0000-0000-0000-000000000012 | Yogurt con cachi | NEUTRO (profilo già neutro: invariato) |
| 026 | b4a00001-0000-0000-0000-000000000007 | Yogurt con cereali e pesche | NEUTRO (profilo già neutro: invariato) |
| 027 | a4900001-0000-0000-0000-000000000008 | Yogurt con ciliegie | NEUTRO (profilo già neutro: invariato) |
| 028 | a4900001-0000-0000-0000-000000000001 | Yogurt con fragole | NEUTRO (profilo già neutro: invariato) |
| 029 | c0000001-0000-0000-0000-000000000005 | Yogurt con mandorle e miele | NEUTRO (profilo già neutro: invariato) |
| 030 | c4000001-0000-0000-0000-000000000007 | Yogurt con more | NEUTRO (profilo già neutro: invariato) |
| 031 | f4000001-0000-0000-0000-000000000006 | Yogurt con pera e noci | NEUTRO (profilo già neutro: invariato) |
| 032 | c4000001-0000-0000-0000-000000000012 | Yogurt con uvetta e nocciole | NEUTRO (profilo già neutro: invariato) |
| 033 | d1000001-0000-0000-0000-000000000010 | Yogurt di soia con frutta | NEUTRO (profilo già neutro: invariato) |
| 034 | c4000001-0000-0000-0000-000000000003 | Yogurt magro con lamponi | NEUTRO (profilo già neutro: invariato) |
| 035 | b3a00001-0000-0000-0000-000000000002 | Barbabietole in insalata | NEUTRO (profilo già neutro: invariato) |
| 036 | b3a00001-0000-0000-0000-000000000010 | Bieta e patate | ITALIA |
| 037 | b3a00001-0000-0000-0000-000000000005 | Bieta saltata | ITALIA |
| 038 | c0000002-0000-0000-0000-000000000005 | Broccoli al vapore | NEUTRO (profilo già neutro: invariato) |
| 039 | a3900001-0000-0000-0000-000000000013 | Broccoli e mandorle | NEUTRO (profilo già neutro: invariato) |
| 040 | f3000001-0000-0000-0000-000000000001 | Carciofi trifolati | ITALIA |
| 041 | c0000002-0000-0000-0000-000000000002 | Carote julienne | NEUTRO (profilo già neutro: invariato) |
| 042 | a3900001-0000-0000-0000-000000000001 | Cavoletti saltati | NEUTRO (profilo già neutro: invariato) |
| 043 | c0000002-0000-0000-0000-000000000007 | Cavolfiore al forno | NEUTRO (profilo già neutro: invariato) |
| 044 | a3900001-0000-0000-0000-000000000011 | Cavolo e mele | NEUTRO (profilo già neutro: invariato) |
| 045 | c3000001-0000-0000-0000-000000000001 | Cavolo rapa saltato | NEUTRO (profilo già neutro: invariato) |
| 046 | f3000001-0000-0000-0000-000000000003 | Cavolo saltato | NEUTRO (profilo già neutro: invariato) |
| 047 | b3a00001-0000-0000-0000-000000000011 | Cavolo verza e carote | NEUTRO (profilo già neutro: invariato) |
| 048 | b3a00001-0000-0000-0000-000000000001 | Cavolo verza saltato | NEUTRO (profilo già neutro: invariato) |
| 049 | a3900001-0000-0000-0000-000000000007 | Cetrioli in insalata | NEUTRO (profilo già neutro: invariato) |
| 050 | c3000001-0000-0000-0000-000000000005 | Cicoria ripassata | ITALIA |
| 051 | f3000001-0000-0000-0000-000000000005 | Cipolle stufate | NEUTRO (profilo già neutro: invariato) |
| 052 | 5c26e1c4-ebd3-4777-841a-21c6d4dd66f2 | Couscous integrale | NEUTRO (profilo già neutro: invariato) |
| 053 | c3000001-0000-0000-0000-000000000002 | Crescione in insalata | NEUTRO (profilo già neutro: invariato) |
| 054 | 2d0adf98-0670-486e-985d-ddc3b11bc6b9 | Farro perlato | NEUTRO (profilo già neutro: invariato) |
| 055 | a3900001-0000-0000-0000-000000000004 | Finocchi gratinati | NEUTRO (profilo già neutro: invariato); rinomina IT/EN: Finocchi al forno / Baked fennel |
| 056 | c3000001-0000-0000-0000-000000000012 | Funghi champignon trifolati | ITALIA |
| 057 | c3000001-0000-0000-0000-000000000011 | Funghi porcini trifolati | ITALIA |
| 058 | f3000001-0000-0000-0000-000000000002 | Funghi trifolati | ITALIA |
| 059 | c3000001-0000-0000-0000-000000000013 | Germogli di soia saltati | TOGLI IT; ruolo_primario → verdura (punto B) |
| 060 | c3000001-0000-0000-0000-000000000004 | Indivia ripassata | ITALIA |
| 061 | b3a00001-0000-0000-0000-000000000007 | Insalata di barbabietole e rucola | NEUTRO (profilo già neutro: invariato) |
| 062 | f3000001-0000-0000-0000-000000000007 | Insalata di carote e arance | NEUTRO (profilo già neutro: invariato) |
| 063 | a3900001-0000-0000-0000-000000000008 | Insalata di finocchi e arance | ITALIA |
| 064 | c0000002-0000-0000-0000-000000000001 | Insalata di pomodori | NEUTRO (profilo già neutro: invariato) |
| 065 | b3a00001-0000-0000-0000-000000000009 | Insalata di scarola e finocchi | NEUTRO (profilo già neutro: invariato) |
| 066 | dddddddd-0000-0000-0000-000000000001 | Insalata mista | NEUTRO (profilo già neutro: invariato) |
| 067 | c3000001-0000-0000-0000-000000000015 | Melagrana e finocchi | NEUTRO (profilo già neutro: invariato) |
| 068 | f3000001-0000-0000-0000-000000000008 | Melanzane al forno | NEUTRO (profilo già neutro: invariato) |
| 069 | c0000002-0000-0000-0000-000000000006 | Melanzane grigliate | NEUTRO (profilo già neutro: invariato) |
| 070 | f7126097-76f3-4155-a0f1-cc2faf3119b5 | Orzo perlato | NEUTRO (profilo già neutro: invariato) |
| 071 | bbbbbbbb-0000-0000-0000-000000000001 | Pane comune | NEUTRO (profilo già neutro: invariato) |
| 072 | 3831a467-9568-4f68-9a3d-0dd610a80ab3 | Pane integrale | NEUTRO (profilo già neutro: invariato) |
| 073 | c3000001-0000-0000-0000-000000000007 | Pastinaca al forno | NEUTRO (profilo già neutro: invariato) |
| 074 | f3000001-0000-0000-0000-000000000006 | Patate al forno | NEUTRO (profilo già neutro: invariato) |
| 075 | 43cb8d0c-4fbd-4874-ac50-9e9b371a1f1f | Patate lesse | NEUTRO (profilo già neutro: invariato) |
| 076 | a3900001-0000-0000-0000-000000000012 | Peperoni e cipolle | NEUTRO (profilo già neutro: invariato) |
| 077 | c0000002-0000-0000-0000-000000000008 | Peperoni saltati | NEUTRO (profilo già neutro: invariato) |
| 078 | a3900001-0000-0000-0000-000000000002 | Porri stufati | NEUTRO (profilo già neutro: invariato) |
| 079 | a3900001-0000-0000-0000-000000000006 | Radicchio grigliato | ITALIA |
| 080 | b3a00001-0000-0000-0000-000000000012 | Rape rosse e finocchi | NEUTRO (profilo già neutro: invariato); rinomina IT/EN: Rape e finocchi / Turnip greens and fennel |
| 081 | b3a00001-0000-0000-0000-000000000003 | Rape saltate | NEUTRO (profilo già neutro: invariato) |
| 082 | c3000001-0000-0000-0000-000000000009 | Ravanelli in insalata | NEUTRO (profilo già neutro: invariato) |
| 083 | 65e3b8ed-d956-4944-bdc7-f5d98051d2a2 | Riso integrale | NEUTRO (profilo già neutro: invariato) |
| 084 | a3900001-0000-0000-0000-000000000005 | Rucola e pomodorini | NEUTRO (profilo già neutro: invariato) |
| 085 | c3000001-0000-0000-0000-000000000010 | Scalogno stufato | NEUTRO (profilo già neutro: invariato) |
| 086 | b3a00001-0000-0000-0000-000000000004 | Scarola ripassata | ITALIA |
| 087 | a3900001-0000-0000-0000-000000000003 | Sedano e carote | NEUTRO (profilo già neutro: invariato) |
| 088 | c0000002-0000-0000-0000-000000000004 | Spinaci saltati | NEUTRO (profilo già neutro: invariato) |
| 089 | c3000001-0000-0000-0000-000000000006 | Taccole saltate | NEUTRO (profilo già neutro: invariato); ruolo_primario → verdura (punto B) |
| 090 | c3000001-0000-0000-0000-000000000008 | Topinambur saltato | NEUTRO (profilo già neutro: invariato) |
| 091 | c3000001-0000-0000-0000-000000000003 | Valeriana con noci | NEUTRO (profilo già neutro: invariato) |
| 092 | b3a00001-0000-0000-0000-000000000008 | Verdure miste al vapore | NEUTRO (profilo già neutro: invariato) |
| 093 | f3000001-0000-0000-0000-000000000004 | Zucca al forno | NEUTRO (profilo già neutro: invariato) |
| 094 | b3a00001-0000-0000-0000-000000000006 | Zucca al forno con rosmarino | NEUTRO (profilo già neutro: invariato) |
| 095 | f3000001-0000-0000-0000-000000000010 | Zucchine e carote julienne | NEUTRO (profilo già neutro: invariato) |
| 096 | a3900001-0000-0000-0000-000000000009 | Zucchine e menta | NEUTRO (profilo già neutro: invariato) |
| 097 | c0000002-0000-0000-0000-000000000003 | Zucchine grigliate | NEUTRO (profilo già neutro: invariato) |
| 098 | f6000001-0000-0000-0000-000000000002 | Banana con cioccolato fondente fuso | NEUTRO |
| 099 | c0000004-0000-0000-0000-000000000006 | Budino al cacao | NEUTRO |
| 100 | f6000001-0000-0000-0000-000000000007 | Budino di banana | NEUTRO |
| 101 | a6900001-0000-0000-0000-000000000008 | Cachi con mascarpone | NEUTRO |
| 102 | a6900001-0000-0000-0000-000000000005 | Ciliegie al forno | NEUTRO |
| 103 | c0000004-0000-0000-0000-000000000002 | Cioccolato fondente | NEUTRO |
| 104 | c6000001-0000-0000-0000-000000000006 | Composta di more | NEUTRO |
| 105 | b6a00001-0000-0000-0000-000000000001 | Composta di prugne | NEUTRO |
| 106 | c6000001-0000-0000-0000-000000000015 | Composta di prugne e cannella | NEUTRO |
| 107 | c6000001-0000-0000-0000-000000000003 | Coppa di mirtilli e yogurt | NEUTRO |
| 108 | a6900001-0000-0000-0000-000000000007 | Coppa gelato con frutta | NEUTRO |
| 109 | c0000004-0000-0000-0000-000000000009 | Crema al cioccolato | NEUTRO |
| 110 | c6000001-0000-0000-0000-000000000004 | Datteri ripieni di mascarpone | NEUTRO |
| 111 | f6000001-0000-0000-0000-000000000009 | Frittelle di banana | NEUTRO |
| 112 | c0000004-0000-0000-0000-000000000008 | Frittelle di mele | ITALIA |
| 113 | a6900001-0000-0000-0000-000000000013 | Gelato alla fragola | NEUTRO |
| 114 | f6000001-0000-0000-0000-000000000010 | Kiwi con miele e mandorle | NEUTRO |
| 115 | f6000001-0000-0000-0000-000000000003 | Macedonia con mandorle | NEUTRO |
| 116 | c6000001-0000-0000-0000-000000000010 | Macedonia con melagrana | NEUTRO |
| 117 | b6a00001-0000-0000-0000-000000000005 | Macedonia con pesche e albicocche | NEUTRO |
| 118 | a6900001-0000-0000-0000-000000000004 | Macedonia con uva e ananas | NEUTRO |
| 119 | c6000001-0000-0000-0000-000000000002 | Macedonia di anguria e melone | NEUTRO |
| 120 | c0000004-0000-0000-0000-000000000005 | Macedonia di frutta | NEUTRO |
| 121 | c0000004-0000-0000-0000-000000000003 | Mela cotta con cannella | NEUTRO |
| 122 | f6000001-0000-0000-0000-000000000004 | Mele al forno con noci | NEUTRO |
| 123 | c0000004-0000-0000-0000-000000000007 | Pere al forno | NEUTRO |
| 124 | b6a00001-0000-0000-0000-000000000002 | Pesche con zucchero | NEUTRO |
| 125 | f6000001-0000-0000-0000-000000000001 | Yogurt con cioccolato fondente e noci | NEUTRO |
| 126 | b6a00001-0000-0000-0000-000000000004 | Yogurt con composta di prugne | NEUTRO |
| 127 | c6000001-0000-0000-0000-000000000007 | Yogurt con fichi secchi | NEUTRO |
| 128 | c0000004-0000-0000-0000-000000000004 | Yogurt con miele e mandorle | NEUTRO |
| 129 | c1000001-0000-0000-0000-000000000001 | Avena salata con verdure | TOGLI IT |
| 130 | b1a00001-0000-0000-0000-000000000014 | Basmati con pollo e verdure | ITALIA |
| 131 | b9000003-0000-0000-0000-000000000012 | Caldo verde (zuppa di cavolo portoghese) | TOGLI IT |
| 132 | f1000001-0000-0000-0000-000000000002 | Ceci e patate al forno | ITALIA |
| 133 | b1a00001-0000-0000-0000-000000000009 | Couscous con ceci | ITALIA |
| 134 | c1000001-0000-0000-0000-000000000019 | Couscous con cicoria | ITALIA |
| 135 | b1a00001-0000-0000-0000-000000000017 | Couscous con verdure e mandorle | ITALIA |
| 136 | b1a00001-0000-0000-0000-000000000003 | Couscous con verdure miste | ITALIA |
| 137 | b1a00001-0000-0000-0000-000000000015 | Farro con barbabietole | ITALIA |
| 138 | c1000001-0000-0000-0000-000000000016 | Farro con pastinaca | ITALIA |
| 139 | a1900001-0000-0000-0000-000000000005 | Farro con radicchio e noci | ITALIA |
| 140 | a1900001-0000-0000-0000-000000000013 | Farro con sedano e carote | ITALIA |
| 141 | c1000001-0000-0000-0000-000000000006 | Farro con soia e verdure | TOGLI IT |
| 142 | e1111111-0000-0000-0000-000000000001 | Farro con verdure e carciofi | ITALIA |
| 143 | f1000001-0000-0000-0000-000000000001 | Farro con zucca e funghi | ITALIA |
| 144 | b1a00001-0000-0000-0000-000000000007 | Farro perlato con pomodoro | ITALIA |
| 145 | c1000001-0000-0000-0000-000000000014 | Grano saraceno con astice | TOGLI IT |
| 146 | b1a00001-0000-0000-0000-000000000018 | Grano saraceno con carciofi | ITALIA |
| 147 | b1a00001-0000-0000-0000-000000000002 | Grano saraceno con funghi | ITALIA |
| 148 | b1a00001-0000-0000-0000-000000000010 | Grano saraceno con zucca | ITALIA |
| 149 | f1000001-0000-0000-0000-000000000005 | Lenticchie con pomodoro | ITALIA |
| 150 | e1111111-0000-0000-0000-000000000004 | Lenticchie in umido con carote | ITALIA |
| 151 | b1a00001-0000-0000-0000-000000000012 | Miglio con cavolo verza | ITALIA |
| 152 | b1a00001-0000-0000-0000-000000000001 | Miglio con verdure | ITALIA |
| 153 | c1000001-0000-0000-0000-000000000010 | Orzo con cavolo rapa | ITALIA |
| 154 | a1900001-0000-0000-0000-000000000002 | Orzo con funghi e piselli | ITALIA |
| 155 | a1900001-0000-0000-0000-000000000008 | Orzo con pomodorini e rucola | ITALIA |
| 156 | b1a00001-0000-0000-0000-000000000016 | Orzo con rape rosse | ITALIA; rinomina IT/EN: Orzo con rape / Barley with turnip greens |
| 157 | c1000001-0000-0000-0000-000000000020 | Orzo con taccole | ITALIA |
| 158 | b1a00001-0000-0000-0000-000000000006 | Riso basmati con verdure | ITALIA |
| 159 | f1000001-0000-0000-0000-000000000003 | Riso con carciofi | ITALIA |
| 160 | 66666666-0001-0001-0001-000000000001 | Riso con carote e cipolla | ITALIA |
| 161 | a1900001-0000-0000-0000-000000000011 | Riso con cavoletti e pancetta | ITALIA; rinomina IT/EN: Riso con cavoletti / Rice with Brussels sprouts |
| 162 | a1900001-0000-0000-0000-000000000007 | Riso con finocchi e arancia | ITALIA |
| 163 | c1000001-0000-0000-0000-000000000005 | Riso con lupini e verdure | ITALIA |
| 164 | f1000001-0000-0000-0000-000000000008 | Riso con spinaci e parmigiano | ITALIA |
| 165 | c1000001-0000-0000-0000-000000000015 | Riso con topinambur | ITALIA |
| 166 | c1000001-0000-0000-0000-000000000018 | Riso con valeriana e noci | ITALIA |
| 167 | 22222222-0001-0001-0001-000000000001 | Riso con verdure | ITALIA |
| 168 | e1111111-0000-0000-0000-000000000002 | Riso con zucca e funghi | ITALIA |
| 169 | b1a00001-0000-0000-0000-000000000005 | Riso venere con gamberi | ITALIA |
| 170 | 44444444-0001-0001-0001-000000000001 | Uova con patate e verdura | ITALIA |
| 171 | b2a00001-0000-0000-0000-000000000004 | Acciughe marinate | ITALIA |
| 172 | c2000001-0000-0000-0000-000000000069 | Aringa con cavolini di Bruxelles e timo | TOGLI IT |
| 173 | c2000001-0000-0000-0000-000000000007 | Aringa marinata | TOGLI IT |
| 174 | 7ec6212f-a46a-4361-a375-4cf5fab03e67 | Ceci arrostiti al timo con zucca e balsamico | ITALIA |
| 175 | 7a7fdbe0-9e8e-4d6d-88de-e27a69d5b686 | Ceci e spinaci in padella | ITALIA |
| 176 | 33333333-0001-0002-0001-000000000002 | Fagioli con verdure | ITALIA |
| 177 | 2b32550a-6d31-497f-a92c-89138f66f491 | Fagioli e cavolo nero in padella | ITALIA; rinomina IT/EN: Fagioli e cavolo riccio in padella / Beans and curly kale in a pan |
| 178 | f2000001-0000-0000-0000-000000000006 | Gamberi con pomodorini | ITALIA |
| 179 | e2222222-0000-0000-0000-000000000001 | Gamberi con zucchine | ITALIA |
| 180 | e6b06e0c-bc5d-4d3a-a09e-9eb3d2a5ae20 | Gamberi e finocchi | ITALIA |
| 181 | c2000001-0000-0000-0000-000000000066 | Halibut con indivia e rosmarino | TOGLI IT |
| 182 | c2000001-0000-0000-0000-000000000048 | Halibut con porro e maggiorana | TOGLI IT |
| 183 | c2000001-0000-0000-0000-000000000056 | Halibut con porro e timo | TOGLI IT |
| 184 | c2000001-0000-0000-0000-000000000043 | Halibut con scarola e rosmarino | TOGLI IT |
| 185 | c2000001-0000-0000-0000-000000000006 | Halibut con verdure | TOGLI IT |
| 186 | 2bff380e-430e-4315-b04e-39cef7d60997 | Insalata di tonno e fagioli | ITALIA |
| 187 | a2900001-0000-0000-0000-000000000014 | Manzo con cavoletti | ITALIA |
| 188 | f2000001-0000-0000-0000-000000000001 | Merluzzo con carciofi | ITALIA |
| 189 | 33a16ffd-8333-4672-90e4-75718b384269 | Merluzzo con cavolo nero | ITALIA; rinomina IT/EN: Merluzzo con cavolo riccio / Cod with curly kale |
| 190 | 22222222-0001-0002-0001-000000000002 | Merluzzo con due contorni | ITALIA |
| 191 | 5ec9b0d2-d57e-4ab7-8c95-6fd94bd0541f | Merluzzo e broccoli al forno | ITALIA |
| 192 | 1376803e-3490-44de-a3be-6b05360ff0ce | Merluzzo e finocchi in padella | ITALIA |
| 193 | c2000001-0000-0000-0000-000000000003 | Nasello al forno | ITALIA |
| 194 | c2000001-0000-0000-0000-000000000052 | Petto di anatra con cavolini di Bruxelles e rosmarino | ITALIA |
| 195 | c2000001-0000-0000-0000-000000000060 | Petto di anatra con rape rosse e maggiorana | ITALIA |
| 196 | e2222222-0000-0000-0000-000000000004 | Petto di tacchino con cavolo | ITALIA |
| 197 | c2000001-0000-0000-0000-000000000062 | Platessa con porro e maggiorana | ITALIA |
| 198 | c2000001-0000-0000-0000-000000000049 | Platessa con porro e timo | ITALIA |
| 199 | c2000001-0000-0000-0000-000000000070 | Platessa con rape rosse e maggiorana | ITALIA |
| 200 | c2000001-0000-0000-0000-000000000061 | Platessa con rape rosse e rosmarino | ITALIA |
| 201 | 8d57b79e-34d4-40e6-80a3-581f86bc4dac | Pollo alle erbe con cavolfiore | ITALIA; rinomina IT/EN: Pollo alle erbe con broccoli / Herb chicken with broccoli |
| 202 | 11111111-0001-0002-0001-000000000002 | Pollo con due contorni | ITALIA |
| 203 | f2000001-0000-0000-0000-000000000002 | Pollo con funghi | ITALIA |
| 204 | b2a00001-0000-0000-0000-000000000008 | Pollo coscia al forno con patate | ITALIA |
| 205 | b2a00001-0000-0000-0000-000000000016 | Pollo coscia con cavolo verza | ITALIA |
| 206 | bbb81e98-489c-4a2a-a821-9239c68e3a26 | Pollo e carciofi in padella | ITALIA |
| 207 | b6d7fce8-3d7b-4c07-b88a-bb6bf3eaa8a3 | Pollo e cavolfiore al forno | ITALIA; rinomina IT/EN: Pollo e broccoli al forno / Baked chicken and broccoli |
| 208 | 072c19c7-f72b-4d60-ac47-3378c2ff9ed8 | Pollo e funghi in padella | ITALIA |
| 209 | 74cc6128-5d99-425e-9bc6-2c919686ffac | Pollo e peperoni in padella | ITALIA |
| 210 | 15aaf1a1-f640-49d1-8978-a3c4879d55fb | Pollo e zucchine alla griglia | ITALIA |
| 211 | a2900001-0000-0000-0000-000000000004 | Polpo con patate | ITALIA |
| 212 | c2000001-0000-0000-0000-000000000057 | Quaglia con porro e timo | ITALIA |
| 213 | c2000001-0000-0000-0000-000000000050 | Quaglia con rape rosse e rosmarino | ITALIA |
| 214 | c2000001-0000-0000-0000-000000000068 | Quaglia con scarola e maggiorana | ITALIA |
| 215 | 49049b50-9e12-4f3f-96be-40144163943b | Salmone alla piastra con rucola | ITALIA |
| 216 | 77777777-0001-0002-0001-000000000002 | Salmone con cavolfiore | ITALIA |
| 217 | 44444444-0001-0002-0001-000000000002 | Salmone con due contorni | ITALIA |
| 218 | f2000001-0000-0000-0000-000000000004 | Salmone con zucca | ITALIA |
| 219 | 46c211d5-aabf-4b97-a428-453441e8337c | Salmone e cavolo verza | ITALIA |
| 220 | b7e7d64c-3767-4ea1-8435-db3a760d2e14 | Salmone e finocchi in padella | ITALIA |
| 221 | 0ef5df81-a692-4f0c-b2b2-b4976236c57f | Sardine e finocchi in padella | ITALIA |
| 222 | 3cd21c4e-760a-423d-b81d-1fd9704bbec5 | Sardine e pomodori in padella | ITALIA |
| 223 | e61a45ed-8bab-4bfb-a367-c6fe0f635e8d | Sardine gratinate veloci | ITALIA |
| 224 | f7eaa72a-08b3-4124-b0a6-11519288465a | Tacchino ai funghi | ITALIA |
| 225 | a2900001-0000-0000-0000-000000000011 | Tacchino con porri | ITALIA |
| 226 | 82196ad1-441e-451d-9326-e2603423016f | Tacchino e carciofi in padella | ITALIA |
| 227 | 759d8f87-e0f8-4ed1-8ac5-eba765226014 | Tempeh alle erbe in padella | TOGLI IT |
| 228 | b2a00001-0000-0000-0000-000000000010 | Tempeh con peperoni | TOGLI IT |
| 229 | 2d83ecf8-642e-4b34-a46f-c2004822aef5 | Tempeh e verdure al forno | TOGLI IT |
| 230 | 29902941-37b1-4ad2-8eac-e2e6e371fb74 | Tofu all'aceto di mele con erba cipollina e mela | TOGLI IT |
| 231 | ec92462d-146c-4589-8e86-9e99171acd44 | Tofu alle erbe con pomodori | TOGLI IT |
| 232 | 03876a15-3217-4c85-9faa-c87d08fce0f1 | Tofu saltato con broccoli | TOGLI IT |
| 233 | b2a00001-0000-0000-0000-000000000009 | Tofu saltato con verdure | TOGLI IT |
| 234 | e2222222-0000-0000-0000-000000000002 | Trota al forno con asparagi | ITALIA |
| 235 | a2900001-0000-0000-0000-000000000013 | Trota con finocchi | ITALIA |
| 236 | 53fafcd9-8d17-425c-95f8-e3c09a04cd8a | Uova e cavolo verza | ITALIA |
| 237 | c0000003-0000-0000-0000-000000000005 | 2 fette biscottate con marmellata | ITALIA |
| 238 | b5a00001-0000-0000-0000-000000000007 | Albicocche e cioccolato fondente | NEUTRO (profilo già neutro: invariato) |
| 239 | b5a00001-0000-0000-0000-000000000002 | Albicocche e mandorle | NEUTRO (profilo già neutro: invariato) |
| 240 | c5000001-0000-0000-0000-000000000011 | Albicocche secche e mandorle | NEUTRO (profilo già neutro: invariato) |
| 241 | c5000001-0000-0000-0000-000000000007 | Anacardi | NEUTRO (profilo già neutro: invariato) |
| 242 | a5900001-0000-0000-0000-000000000011 | Ananas con mandorle | NEUTRO (profilo già neutro: invariato) |
| 243 | a5900001-0000-0000-0000-000000000003 | Ananas fresco | NEUTRO (profilo già neutro: invariato) |
| 244 | c5000001-0000-0000-0000-000000000001 | Anguria fresca | NEUTRO (profilo già neutro: invariato) |
| 245 | f5000001-0000-0000-0000-000000000008 | Arancia e cioccolato fondente | NEUTRO (profilo già neutro: invariato) |
| 246 | c0000003-0000-0000-0000-000000000007 | Arancia e mandorle | NEUTRO (profilo già neutro: invariato) |
| 247 | f5000001-0000-0000-0000-000000000001 | Banana e cioccolato fondente | NEUTRO (profilo già neutro: invariato) |
| 248 | c0000003-0000-0000-0000-000000000001 | Banana e mandorle | NEUTRO (profilo già neutro: invariato) |
| 249 | f5000001-0000-0000-0000-000000000006 | Banana e noci | NEUTRO (profilo già neutro: invariato) |
| 250 | a5900001-0000-0000-0000-000000000013 | Cachi e cioccolato fondente | NEUTRO (profilo già neutro: invariato) |
| 251 | a5900001-0000-0000-0000-000000000006 | Cachi e noci | NEUTRO (profilo già neutro: invariato) |
| 252 | a5900001-0000-0000-0000-000000000012 | Ciliegie e yogurt | NEUTRO (profilo già neutro: invariato) |
| 253 | a5900001-0000-0000-0000-000000000005 | Ciliegie fresche | NEUTRO (profilo già neutro: invariato) |
| 254 | c5000001-0000-0000-0000-000000000014 | Clementine | NEUTRO (profilo già neutro: invariato) |
| 255 | c5000001-0000-0000-0000-000000000013 | Cocco fresco | NEUTRO (profilo già neutro: invariato) |
| 256 | c5000001-0000-0000-0000-000000000009 | Datteri | NEUTRO (profilo già neutro: invariato) |
| 257 | c5000001-0000-0000-0000-000000000010 | Fichi secchi | NEUTRO (profilo già neutro: invariato) |
| 258 | a5900001-0000-0000-0000-000000000001 | Fragole e yogurt | NEUTRO (profilo già neutro: invariato) |
| 259 | b5a00001-0000-0000-0000-000000000012 | Frutta secca mista (mandorle e noci) | NEUTRO (profilo già neutro: invariato) |
| 260 | c0000003-0000-0000-0000-000000000006 | Kiwi e yogurt | NEUTRO (profilo già neutro: invariato) |
| 261 | c5000001-0000-0000-0000-000000000003 | Lamponi freschi | NEUTRO (profilo già neutro: invariato) |
| 262 | f5000001-0000-0000-0000-000000000005 | Mela e cioccolato fondente | NEUTRO (profilo già neutro: invariato) |
| 263 | c0000003-0000-0000-0000-000000000004 | Mela e mandorle | NEUTRO (profilo già neutro: invariato) |
| 264 | c5000001-0000-0000-0000-000000000015 | Melagrana | NEUTRO (profilo già neutro: invariato) |
| 265 | c5000001-0000-0000-0000-000000000002 | Melone fresco | NEUTRO (profilo già neutro: invariato) |
| 266 | c5000001-0000-0000-0000-000000000004 | Mirtilli freschi | NEUTRO (profilo già neutro: invariato) |
| 267 | c5000001-0000-0000-0000-000000000005 | More fresche | NEUTRO (profilo già neutro: invariato) |
| 268 | c5000001-0000-0000-0000-000000000008 | Nocciole | NEUTRO (profilo già neutro: invariato) |
| 269 | f5000001-0000-0000-0000-000000000003 | Pera e cioccolato fondente | NEUTRO (profilo già neutro: invariato) |
| 270 | c0000003-0000-0000-0000-000000000002 | Pera e noci | NEUTRO (profilo già neutro: invariato) |
| 271 | f5000001-0000-0000-0000-000000000010 | Pera e yogurt | NEUTRO (profilo già neutro: invariato) |
| 272 | b5a00001-0000-0000-0000-000000000011 | Pesche e cioccolato fondente | NEUTRO (profilo già neutro: invariato) |
| 273 | b5a00001-0000-0000-0000-000000000001 | Pesche fresche | NEUTRO (profilo già neutro: invariato) |
| 274 | c5000001-0000-0000-0000-000000000006 | Pistacchi | NEUTRO (profilo già neutro: invariato) |
| 275 | b5a00001-0000-0000-0000-000000000008 | Prugne e noci | NEUTRO (profilo già neutro: invariato) |
| 276 | b5a00001-0000-0000-0000-000000000003 | Prugne fresche | NEUTRO (profilo già neutro: invariato) |
| 277 | a5900001-0000-0000-0000-000000000008 | Savoiardi con caffè | ITALIA |
| 278 | a5900001-0000-0000-0000-000000000009 | Uva e cioccolato fondente | NEUTRO (profilo già neutro: invariato) |
| 279 | a5900001-0000-0000-0000-000000000002 | Uva e mandorle | NEUTRO (profilo già neutro: invariato) |
| 280 | c5000001-0000-0000-0000-000000000012 | Uvetta e noci | NEUTRO (profilo già neutro: invariato) |
| 281 | f5000001-0000-0000-0000-000000000007 | Yogurt con banana e mandorle | NEUTRO (profilo già neutro: invariato) |
| 282 | a5900001-0000-0000-0000-000000000007 | Yogurt con cioccolato e fragole | NEUTRO (profilo già neutro: invariato) |
| 283 | b5a00001-0000-0000-0000-000000000004 | Yogurt con pesche e miele | NEUTRO (profilo già neutro: invariato) |
| 284 | b5a00001-0000-0000-0000-000000000010 | Yogurt con prugne e mandorle | NEUTRO (profilo già neutro: invariato) |
| 285 | cccccccc-0000-0000-0000-000000000002 | Yogurt e arancia | NEUTRO (profilo già neutro: invariato) |
| 286 | cccccccc-0000-0000-0000-000000000003 | Yogurt e kiwi | NEUTRO (profilo già neutro: invariato) |
| 287 | cccccccc-0000-0000-0000-000000000001 | Yogurt e mela | NEUTRO (profilo già neutro: invariato) |
| 288 | f5000001-0000-0000-0000-000000000002 | Yogurt e noci | NEUTRO (profilo già neutro: invariato) |

Punto B: oltre a Taccole saltate e Germogli di soia saltati, già presenti fra le 288 righe, vengono trattati i due contorni fuori da questo elenco: a4000001-0000-0000-0000-000000000079 Germogli di soia saltati con zenzero e ab000001-0000-0000-0000-000000000003 Kongnamul (germogli di soia conditi). Per questi due si rimuove proteina_principale da ruoli_coperti; per tutti e quattro ruolo_primario diventa verdura. Non si aggiungono altri ruoli coperti.
