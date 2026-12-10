# Catalogo — revisione piatti normali

Base locale `c950d9d`. Il filtro Italia della fotografia del 6 dicembre dà 515 piatti. Il CSV della fase 3 ne dà 506, di cui 501 in comune. L’unione ha 520 ID, compresi 36 dolci. Per gli ID condivisi questa revisione usa nome e ingredienti della fotografia. Per i cinque ID presenti solo nel CSV usa il nome del CSV e gli ingredienti della fotografia completa.

Per passare servono un abbinamento da cucina di casa, almeno tre siti ammessi con lo stesso ingrediente e abbinamento principale, e un nome comune. I siti ammessi sono GialloZafferano, Cucchiaio d’Argento, Misya, Fatto in casa da Benedetta, Cookist, Sale&Pepe e Il Club delle Ricette. In C il CSV distingue le fonti della proposta da eventuali fonti del piatto attuale.

**Totali.** A 69, B 1, C 12, D 438. Dei D, 400 richiedono ancora verifiche e 38 hanno una motivazione concreta.

Prima lettura a gruppi con GPT-6 Luna. Il secondo esame con GPT-6.2 Astra risulta registrato per 475 righe. Il revisore ha consultato i risultati indicizzati per tutte le 475 righe e ha documentato un confronto puntuale per 49 ID. La verifica delle pagine su tutti e sette i siti rimane incompleta. Le occorrenze D da approfondire comprendono anche alimenti comuni da consumare come sono, per i quali chiedere tre ricette penalizza il piatto. Gli esiti D documentano la mancata promozione secondo il criterio e richiedono una decisione prima di qualunque rimozione.

[CSV con esiti, ingredienti e fonti](revisione-piatti-normali.csv) · [Disponibilità](revisione-disponibilita.csv) · [Dettaglio verifiche del 6 dicembre](audit-6-dicembre.csv)

## Altri piatti (484)

### A. OK così (68)

[Elenco e prove nel CSV](revisione-piatti-normali.csv)

### B. Nome da semplificare (1)

- Polenta con funghi champignon → Polenta con funghi

### C. Da correggere (11)

- Fette biscottate con ricotta e pera → Fette biscottate con ricotta, miele e una spolverata di cioccolato. Servire la pera a parte ed eliminare l’olio.. Nella scheda figurano 10 g di olio. Per la colazione dolce si può riprendere la preparazione con ricotta sulle fette. La pera può essere servita a parte. [Ricetta 1](https://blog.giallozafferano.it/msp/fette-ricotta-cioccolato/)
- Yogurt con cereali e banana → Eliminare i 10 g di olio e preparare una coppetta di yogurt, banana e cornflakes.. Olio di oliva nello yogurt. La ricetta aperta alterna yogurt, banana e cornflakes. [Ricetta 1](https://blog.giallozafferano.it/incucinadaeva/coppa-yogurt-banana-corn-flakes/)
- Yogurt con mandorle e miele → Eliminare i 10 g di olio. Conservare yogurt, mandorle e miele.. Olio di oliva nello yogurt. GialloZafferano documenta yogurt, miele e mandorle insieme, con altra frutta secca a piacere. [Ricetta 1](https://blog.giallozafferano.it/lebistro/yogurt-e-frutta-secca/)
- Carote al limone e prezzemolo → Sostituire il basilico con prezzemolo.. Il titolo indica prezzemolo, la scheda contiene basilico. La fonte condisce le carote con limone, olio e prezzemolo. [Ricetta 1](https://blog.giallozafferano.it/rosy1977/carote-al-limone-lessevapore/)
- Zucca al forno con rosmarino → Aggiungere rosmarino alla zucca al forno.. La scheda contiene zucca e olio. Manca il rosmarino dichiarato. Il Club documenta la cottura con questo aroma. [Ricetta 1](https://www.ilclubdellericette.it/ricetta/zucca-al-forno), [Ricetta 2](https://www.misya.info/ricetta/zucca-al-forno.htm)
- Insalata di tonno e fagioli → Rimuovere i broccoli. Servire i fagioli con tonno e cipolla.. La scheda include anche 150 g di broccoli. La preparazione domestica delle due fonti unisce tonno, fagioli e cipolla. [Ricetta 1](https://www.ilclubdellericette.it/ricetta/insalata-di-tonno-fagioli-e-cipolle-di-tropea), [Ricetta 2](https://www.misya.info/ricetta/insalata-di-fagioli-e-tonno.htm)
- Pollo con due contorni → Preparare pollo con broccoli in padella. Servire gli spinaci separatamente.. Il nome non identifica le due verdure. La fonte per il petto di pollo con broccoli documenta un secondo preparabile in un solo tegame. [Ricetta 1](https://blog.giallozafferano.it/pelledipollo/ricetta-petto-di-pollo-con-broccoli-in-padella/)
- Pollo e funghi in padella → Preparare pollo con funghi in padella e tenere i broccoli come contorno separato.. Il nome tace i 150 g di broccoli. È documentata la ricetta di pollo e funghi in padella. [Ricetta 1](https://blog.giallozafferano.it/lacucinadimara/fettine-di-pollo-con-funghi-in-padella/)
- Salmone alla piastra con rucola → Preparare salmone alla piastra con salsa di rucola e limone. Servire i broccoli a parte.. I 150 g di broccoli sono un contorno distinto. La fonte accompagna il salmone grigliato con una salsa di rucola e limone. [Ricetta 1](https://blog.giallozafferano.it/nocemoscata/salmone-alla-piastra-con-salsa-di-rucola/)
- Sarde in padella con finocchietto → Preparare sardine in padella. Servire i finocchi come contorno separato.. I 200 g di finocchi sono bulbi di finocchio. Il titolo indica invece finocchietto. [Ricetta 1](https://blog.giallozafferano.it/cucinandoepasticciando/2024/05/ricetta-sardine-saporite-in-padella.html)
- Torta pasqualina → Sostituire la pasta fillo con brisée, mantenendo spinaci, ricotta e uova.. La pasta fillo differisce dalla base tradizionale. Misya documenta una versione casalinga con brisée e cita la sfoglia. [Ricetta 1](https://www.misya.info/ricetta/torta-pasqualina.htm)

### D. Da togliere o verificare (404)

- Caffè con pane e marmellata. Ingredienti controllati (Pane, Caffè espresso, Marmellata). Nella fotografia del 6 dicembre è documentato il criterio «pane a colazione».
- Latte e cacao con pane. Ingredienti controllati (Latte parzialmente scremato, Pane, Cacao in polvere). Nella fotografia del 6 dicembre è documentato il criterio «pane a colazione».
- Pane carasau con pomodoro. Ingredienti controllati (Pomodoro, Pane carasau). Nella fotografia del 6 dicembre è documentato il criterio «pane a colazione».
- Pane con albicocche. Ingredienti controllati (Albicocche, Pane). Nella fotografia del 6 dicembre è documentato il criterio «pane a colazione».
- Pane con marmellata e albicocche. Ingredienti controllati (Albicocche, Pane, Marmellata). Nella fotografia del 6 dicembre è documentato il criterio «pane a colazione».
- Pane con mela e cannella. Ingredienti controllati (Mela, Pane, Cannella). Nella fotografia del 6 dicembre è documentato il criterio «pane a colazione».
- Pane con miele e noci. Ingredienti controllati (Pane, Miele, Noci). Nella fotografia del 6 dicembre è documentato il criterio «pane a colazione».
- Pane con ricotta e miele. Ingredienti controllati (Pane, Ricotta, Miele). Nella fotografia del 6 dicembre è documentato il criterio «pane a colazione».
- Pane integrale con marmellata. Ingredienti controllati (Pane integrale, Marmellata). Nella fotografia del 6 dicembre è documentato il criterio «pane a colazione».
- Pane senza glutine tostato con marmellata. Ingredienti controllati (Pane senza glutine, Marmellata). Nella fotografia del 6 dicembre è documentato il criterio «pane a colazione».
- Pane tostato con mandorle e banana. Ingredienti controllati (Banana, Pane, Mandorle). Nella fotografia del 6 dicembre è documentato il criterio «pane a colazione».
- Pane tostato con prugne e mandorle. Ingredienti controllati (Prugna, Pane, Mandorle). Nella fotografia del 6 dicembre è documentato il criterio «pane a colazione».
- Succo darancia con pane. Ingredienti controllati (Succo di arancia, Pane). Nella fotografia del 6 dicembre è documentato il criterio «pane a colazione».
- Couscous integrale. Ingredienti controllati (Couscous integrale). Nella fotografia del 6 dicembre è documentato il criterio «amido scondito, elenco della migrazione».
- Crescione in insalata. Ingredienti controllati (Crescione). Nella fotografia del 6 dicembre è documentato il criterio «crescione».
- Farro perlato. Ingredienti controllati (Farro perlato). Nella fotografia del 6 dicembre è documentato il criterio «amido scondito, elenco della migrazione».
- Orzo perlato. Ingredienti controllati (Orzo perlato). Nella fotografia del 6 dicembre è documentato il criterio «amido scondito, elenco della migrazione».
- Pasta integrale. Ingredienti controllati (Pasta integrale). Nella fotografia del 6 dicembre è documentato il criterio «amido scondito, elenco della migrazione».
- Riso integrale. Ingredienti controllati (Riso integrale). Nella fotografia del 6 dicembre è documentato il criterio «amido scondito, elenco della migrazione».
- Pasta con crescione e limone. La scheda contiene 80 g di crescione, ingrediente escluso il 6 dicembre, e 30 g di limone. Sale&Pepe propone un pesto di germogli con ricotta, che differisce dal condimento schedato.
- Pasta con granchio. Ingredienti controllati (Granchio, Pasta secca, Pomodoro). Nella fotografia del 6 dicembre è documentato il criterio «granchio».
- Riso con lupini e verdure. Ingredienti controllati (Zucchina, Riso bianco, Lupini pronti in salamoia, sgocciolati). Nella fotografia del 6 dicembre è documentato il criterio «lupini».
- Capesante con cavolini di Bruxelles e salvia. Ingredienti controllati (Capesante, Cavolini di Bruxelles, Salvia). Nella fotografia del 6 dicembre è documentato il criterio «capesante».
- Cinghiale in umido. Cinghiale e pomodoro sono documentati in tre ricette in umido. Rimane il criterio della cucina settimanale: la selvaggina e la preparazione lunga motivano l’esclusione per questo catalogo.
- Gamberi aglio e prezzemolo. Il prezzemolo manca dalla scheda, che comprende 150 g di broccoli e 80 g di rucola. La ricetta proposta dal titolo è incoerente con gli ingredienti.
- Lupini con finocchi, arancia e aceto. Ingredienti controllati (Finocchio, Lupini pronti in salamoia, sgocciolati, Arancia, Aceto di vino, Prezzemolo). Nella fotografia del 6 dicembre è documentato il criterio «lupini».
- Petto di anatra con cavolini di Bruxelles e rosmarino. Ingredienti controllati (Petto di anatra, Cavolini di Bruxelles, Rosmarino). Nella fotografia del 6 dicembre è documentato il criterio «anatra».
- Petto di anatra con rape rosse e maggiorana. Ingredienti controllati (Petto di anatra, Rape rosse, Maggiorana). Nella fotografia del 6 dicembre è documentato il criterio «anatra».
- Petto di anatra con scarola e salvia. Ingredienti controllati (Petto di anatra, Scarola, Salvia). Nella fotografia del 6 dicembre è documentato il criterio «anatra».
- Platessa con crescione e maggiorana. Il crescione pesa 60 g per 150 g di platessa e figura fra le esclusioni del 6 dicembre. La ricerca mirata per pesce, foglia e maggiorana non ha fornito ricette equivalenti.
- Quaglia con porro e timo. Ingredienti controllati (Porro, Quaglia, Timo fresco). Nella fotografia del 6 dicembre è documentato il criterio «quaglia».
- Quaglia con rape rosse e rosmarino. Ingredienti controllati (Quaglia, Rape rosse, Rosmarino). Nella fotografia del 6 dicembre è documentato il criterio «quaglia».
- Quaglia con rape rosse e salvia. Ingredienti controllati (Quaglia, Rape rosse, Salvia). Nella fotografia del 6 dicembre è documentato il criterio «quaglia».
- Quaglia con scarola e maggiorana. Ingredienti controllati (Quaglia, Scarola, Maggiorana). Nella fotografia del 6 dicembre è documentato il criterio «quaglia».
- Vitello magro con crescione e maggiorana. Ingredienti controllati (Vitello magro, Crescione, Maggiorana). Nella fotografia del 6 dicembre è documentato il criterio «crescione».
- Vitello magro con crescione e rosmarino. Ingredienti controllati (Vitello magro, Crescione, Rosmarino). Nella fotografia del 6 dicembre è documentato il criterio «crescione».
- Cocco fresco. Ingredienti controllati (Cocco fresco). Nella fotografia del 6 dicembre è documentato il criterio «cocco fresco».

<details>
<summary>Verifiche da completare</summary>

- Arancia. Arancia. Alimento consumato tal quale. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Banana. Banana. Alimento consumato tal quale. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Bevanda vegetale con fiocchi di mais senza glutine. Latte di mandorla, Fiocchi di mais senza glutine. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Biscotti secchi. Biscotti secchi. Alimento consumato tal quale. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Cereali con latte di mandorla. Latte di mandorla, Cornflakes. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Cereali con latte di soia. Latte di soia non zuccherato, Cornflakes. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Cereali con latte e kiwi. Latte parzialmente scremato, Kiwi, Cornflakes. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Cereali da colazione. Cornflakes. Alimento consumato tal quale. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Cornflakes con latte e mandorle. Latte parzialmente scremato, Cornflakes, Mandorle. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Cornflakes con pesche. Latte parzialmente scremato, Pesche, Cornflakes. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Cornflakes con uva. Latte parzialmente scremato, Uva, Cornflakes. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Cornflakes con yogurt e kiwi. Yogurt bianco, Kiwi, Cornflakes. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Crema di riso con frutta. Latte di mandorla, Banana, Crema di riso, in polvere. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Fette biscottate. Fette biscottate. Alimento consumato tal quale. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Fette biscottate con marmellata. Fette biscottate, Marmellata. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Fette biscottate con prugne. Prugna, Fette biscottate. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Fiocchi d'avena. Fiocchi di avena. Alimento consumato tal quale. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Friselle con pomodoro e origano. Pomodoro, Friselle, Origano secco. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Gallette di riso con marmellata e frutta. Banana, Gallette di riso, Marmellata. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Gallette di riso con mela, uvetta e lino. Mela, Gallette di riso, Uvetta, Marmellata, Semi di lino. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Gallette di riso con pera, uvetta e lino. Pera, Gallette di riso, Uvetta, Marmellata, Semi di lino. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Kiwi. Kiwi. Alimento consumato tal quale. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Latte. Latte parzialmente scremato. Alimento consumato tal quale. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Latte con savoiardi e albicocche. Latte parzialmente scremato, Albicocche, Savoiardi. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Latte di soia. Latte di soia non zuccherato. Alimento consumato tal quale. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Macedonia con yogurt di soia. Yogurt di soia, Banana, Kiwi, Mela, Uva. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Mela. Mela. Alimento consumato tal quale. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Pera. Pera. Alimento consumato tal quale. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Yogurt bianco. Yogurt bianco. Alimento consumato tal quale. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Yogurt con banana e cacao. Yogurt bianco, Banana, Cacao in polvere. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Yogurt con cachi. Yogurt bianco, Cachi. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Yogurt con ciliegie. Yogurt bianco, Ciliegie. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Yogurt con fragole. Yogurt bianco, Fragole. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Yogurt con more. Yogurt bianco, More. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Yogurt con pera e noci. Yogurt bianco, Pera, Noci. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Yogurt con uvetta e nocciole. Yogurt bianco, Uvetta, Nocciole. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Yogurt di soia. Yogurt di soia. Alimento consumato tal quale. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Yogurt di soia con frutta. Yogurt di soia, Mela. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Yogurt di soia con frutta e semi. Yogurt di soia, Frutti di bosco, Semi di lino. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Yogurt magro con lamponi. Yogurt magro, Lamponi. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Barbabietole in insalata. Ingredienti da documentare per «Barbabietole in insalata»: Barbabietole. La verifica di tre fonti equivalenti resta aperta.
- Bieta e patate. Ingredienti da documentare per «Bieta e patate»: Bietola, Patate bianche. La verifica di tre fonti equivalenti resta aperta.
- Bieta saltata. Ingredienti da documentare per «Bieta saltata»: Bietola. La verifica di tre fonti equivalenti resta aperta.
- Broccoli aglio e peperoncino. Ingredienti da documentare per «Broccoli aglio e peperoncino»: Broccoli, Limone, Aglio, Peperoncino fresco. La verifica di tre fonti equivalenti resta aperta.
- Broccoli al vapore. Ingredienti da documentare per «Broccoli al vapore»: Broccoli. La verifica di tre fonti equivalenti resta aperta.
- Broccoli e mandorle. Ingredienti da documentare per «Broccoli e mandorle»: Broccoli, Mandorle. La verifica di tre fonti equivalenti resta aperta.
- Caponata leggera. Ingredienti da documentare per «Caponata leggera»: Melanzane, Pomodoro, Cipolle, Carota, Aceto di vino, Zucchero. La verifica di tre fonti equivalenti resta aperta.
- Carote julienne. Ingredienti da documentare per «Carote julienne»: Carota. La verifica di tre fonti equivalenti resta aperta.
- Cavoletti saltati. Ingredienti da documentare per «Cavoletti saltati»: Cavolini di Bruxelles. La verifica di tre fonti equivalenti resta aperta.
- Cavolfiore al forno. Ingredienti da documentare per «Cavolfiore al forno»: Cavolfiore. La verifica di tre fonti equivalenti resta aperta.
- Cavolfiore al forno. Ingredienti da documentare per «Cavolfiore al forno»: Cavolfiore, Limone, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Cavolfiore gratinato al forno. Ingredienti da documentare per «Cavolfiore gratinato al forno»: Cavolfiore, Parmigiano, Pangrattato. La verifica di tre fonti equivalenti resta aperta.
- Cavolo e mele. Ingredienti da documentare per «Cavolo e mele»: Cavolo, Mela. La verifica di tre fonti equivalenti resta aperta.
- Cavolo nero saltato. La lista ingredienti indica cavolo riccio; il nome specifica cavolo nero. Verificare specie o varietà nella scheda prima di equiparare le ricette. La verifica di tre fonti equivalenti resta aperta.
- Cavolo rapa saltato. Ingredienti da documentare per «Cavolo rapa saltato»: Cavolo rapa. La verifica di tre fonti equivalenti resta aperta.
- Cavolo saltato. Ingredienti da documentare per «Cavolo saltato»: Cavolo. La verifica di tre fonti equivalenti resta aperta.
- Cavolo verza e carote. Ingredienti da documentare per «Cavolo verza e carote»: Cavolo verza, Carota. La verifica di tre fonti equivalenti resta aperta.
- Cavolo verza saltato. Ingredienti da documentare per «Cavolo verza saltato»: Cavolo verza. La verifica di tre fonti equivalenti resta aperta.
- Cetrioli in insalata. Ingredienti da documentare per «Cetrioli in insalata»: Cetrioli. La verifica di tre fonti equivalenti resta aperta.
- Cipolle al forno. Ingredienti da documentare per «Cipolle al forno»: Cipolle, Aceto di vino. La verifica di tre fonti equivalenti resta aperta.
- Cipolle stufate. Ingredienti da documentare per «Cipolle stufate»: Cipolle. La verifica di tre fonti equivalenti resta aperta.
- Fagiolini all'agro. Ingredienti da documentare per «Fagiolini all'agro»: Fagiolini, Limone. La verifica di tre fonti equivalenti resta aperta.
- Finocchi al forno. Ingredienti da documentare per «Finocchi al forno»: Finocchi. La verifica di tre fonti equivalenti resta aperta.
- Finocchi gratinati al forno. Ingredienti da documentare per «Finocchi gratinati al forno»: Finocchi, Parmigiano, Pangrattato. La verifica di tre fonti equivalenti resta aperta.
- Funghi trifolati. Ingredienti da documentare per «Funghi trifolati»: Funghi cremini. La verifica di tre fonti equivalenti resta aperta.
- Gallette di riso. Ingredienti da documentare per «Gallette di riso»: Gallette di riso. La verifica di tre fonti equivalenti resta aperta.
- Gallette di riso al sesamo. Ingredienti da documentare per «Gallette di riso al sesamo»: Gallette di riso sesamo. La verifica di tre fonti equivalenti resta aperta.
- Indivia ripassata. Ingredienti da documentare per «Indivia ripassata»: Indivia. La verifica di tre fonti equivalenti resta aperta.
- Insalata di barbabietole e rucola. Ingredienti da documentare per «Insalata di barbabietole e rucola»: Barbabietole, Rucola. La verifica di tre fonti equivalenti resta aperta.
- Insalata di carote e arance. Ingredienti da documentare per «Insalata di carote e arance»: Carota, Arancia. La verifica di tre fonti equivalenti resta aperta.
- Insalata di finocchi. Ingredienti da documentare per «Insalata di finocchi»: Finocchi, Limone. La verifica di tre fonti equivalenti resta aperta.
- Insalata di rucola e pomodorini. Ingredienti da documentare per «Insalata di rucola e pomodorini»: Pomodoro, Rucola, Limone. La verifica di tre fonti equivalenti resta aperta.
- Insalata di scarola e finocchi. Ingredienti da documentare per «Insalata di scarola e finocchi»: Finocchi, Scarola. La verifica di tre fonti equivalenti resta aperta.
- Insalata mista. Ingredienti da documentare per «Insalata mista»: Pomodoro, Spinaci. La verifica di tre fonti equivalenti resta aperta.
- Melagrana e finocchi. Insalata invernale plausibile. Una ricetta abbina direttamente finocchi e melagrana; Cookist propone quest’ultima come variante nell’insalata di arance. Un solo dominio diretto.
- Pane. Ingredienti da documentare per «Pane»: Pane. La verifica di tre fonti equivalenti resta aperta.
- Pane carasau. Ingredienti da documentare per «Pane carasau»: Pane carasau. La verifica di tre fonti equivalenti resta aperta.
- Pane comune. Ingredienti da documentare per «Pane comune»: Pane. La verifica di tre fonti equivalenti resta aperta.
- Pane di segale. Ingredienti da documentare per «Pane di segale»: Pane di segale. La verifica di tre fonti equivalenti resta aperta.
- Pane integrale. Ingredienti da documentare per «Pane integrale»: Pane integrale. La verifica di tre fonti equivalenti resta aperta.
- Pane integrale. Ingredienti da documentare per «Pane integrale»: Pane integrale. La verifica di tre fonti equivalenti resta aperta.
- Pane senza glutine. Ingredienti da documentare per «Pane senza glutine»: Pane senza glutine. La verifica di tre fonti equivalenti resta aperta.
- Patate in padella. Ingredienti da documentare per «Patate in padella»: Patate bianche. La verifica di tre fonti equivalenti resta aperta.
- Patate schiacciate all'olio e prezzemolo. Ingredienti da documentare per «Patate schiacciate all'olio e prezzemolo»: Patate bianche, Prezzemolo. La verifica di tre fonti equivalenti resta aperta.
- Peperoni saltati. Ingredienti da documentare per «Peperoni saltati»: Peperone giallo. La verifica di tre fonti equivalenti resta aperta.
- Polenta. Ingredienti da documentare per «Polenta»: Polenta cotta. La verifica di tre fonti equivalenti resta aperta.
- Pomodori al forno. Ingredienti da documentare per «Pomodori al forno»: Pomodoro, Aglio, Timo fresco. La verifica di tre fonti equivalenti resta aperta.
- Porri stufati. Ingredienti da documentare per «Porri stufati»: Porri. La verifica di tre fonti equivalenti resta aperta.
- Purè di patate leggero. Ingredienti da documentare per «Purè di patate leggero»: Patate bianche. La verifica di tre fonti equivalenti resta aperta.
- Radicchio alla griglia. Ingredienti da documentare per «Radicchio alla griglia»: Radicchio, Aceto di vino. La verifica di tre fonti equivalenti resta aperta.
- Radicchio grigliato. Ingredienti da documentare per «Radicchio grigliato»: Radicchio. La verifica di tre fonti equivalenti resta aperta.
- Rape e finocchi. Ingredienti da documentare per «Rape e finocchi»: Finocchi, Rape. La verifica di tre fonti equivalenti resta aperta.
- Rape saltate. Ingredienti da documentare per «Rape saltate»: Rape. La verifica di tre fonti equivalenti resta aperta.
- Ravanelli in insalata. Ingredienti da documentare per «Ravanelli in insalata»: Ravanelli. La verifica di tre fonti equivalenti resta aperta.
- Rucola e pomodorini. Ingredienti da documentare per «Rucola e pomodorini»: Pomodoro, Rucola. La verifica di tre fonti equivalenti resta aperta.
- Scalogno stufato. Ingredienti da documentare per «Scalogno stufato»: Scalogno. La verifica di tre fonti equivalenti resta aperta.
- Scarola ripassata. Ingredienti da documentare per «Scarola ripassata»: Scarola. La verifica di tre fonti equivalenti resta aperta.
- Sedano e carote. Ingredienti da documentare per «Sedano e carote»: Carota, Sedano. La verifica di tre fonti equivalenti resta aperta.
- Spinaci al limone. Ingredienti da documentare per «Spinaci al limone»: Spinaci, Limone, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Taccole saltate. Ingredienti da documentare per «Taccole saltate»: Taccole. La verifica di tre fonti equivalenti resta aperta.
- Topinambur al forno. Ingredienti da documentare per «Topinambur al forno»: Topinambur. La verifica di tre fonti equivalenti resta aperta.
- Topinambur saltato. Ingredienti da documentare per «Topinambur saltato»: Topinambur. La verifica di tre fonti equivalenti resta aperta.
- Valeriana con noci. Ingredienti da documentare per «Valeriana con noci»: Valeriana, Noci. La verifica di tre fonti equivalenti resta aperta.
- Verdure miste al vapore. Ingredienti da documentare per «Verdure miste al vapore»: Broccoli, Carota. La verifica di tre fonti equivalenti resta aperta.
- Zucca in umido con pomodoro e salvia. Ingredienti da documentare per «Zucca in umido con pomodoro e salvia»: Zucca delicata, Passata di pomodoro, Aglio, Salvia. La verifica di tre fonti equivalenti resta aperta.
- Zucchine e carote julienne. Ingredienti da documentare per «Zucchine e carote julienne»: Zucchina, Carota. La verifica di tre fonti equivalenti resta aperta.
- Zucchine e menta. La menta nel titolo manca dagli ingredienti. La verifica di tre fonti equivalenti resta aperta.
- Basmati con pollo e verdure. Ingredienti da documentare per «Basmati con pollo e verdure»: Zucchina, Petto di pollo, Riso basmati. La verifica di tre fonti equivalenti resta aperta.
- Ceci e patate al forno. Ingredienti da documentare per «Ceci e patate al forno»: Patate bianche, Ceci. La verifica di tre fonti equivalenti resta aperta.
- Couscous con ceci. Ingredienti da documentare per «Couscous con ceci»: Ceci, Carota, Couscous integrale. La verifica di tre fonti equivalenti resta aperta.
- Couscous con cicoria. Ingredienti da documentare per «Couscous con cicoria»: Cicoria, Couscous integrale. La verifica di tre fonti equivalenti resta aperta.
- Couscous con verdure e mandorle. Ingredienti da documentare per «Couscous con verdure e mandorle»: Zucchina, Couscous integrale, Mandorle. La verifica di tre fonti equivalenti resta aperta.
- Couscous con verdure miste. Ingredienti da documentare per «Couscous con verdure miste»: Zucchina, Carota, Couscous integrale. La verifica di tre fonti equivalenti resta aperta.
- Farro con barbabietole. Ingredienti da documentare per «Farro con barbabietole»: Barbabietole, Farro perlato. La verifica di tre fonti equivalenti resta aperta.
- Farro con radicchio e noci. Ingredienti da documentare per «Farro con radicchio e noci»: Radicchio, Spelta, Noci. La verifica di tre fonti equivalenti resta aperta.
- Farro con sedano e carote. Ingredienti da documentare per «Farro con sedano e carote»: Carota, Spelta, Sedano. La verifica di tre fonti equivalenti resta aperta.
- Farro con topinambur. Spelta e topinambur formano il primo. La minestra con porro di GialloZafferano documenta il binomio, ma la consistenza e il procedimento differiscono. Tre ricette equivalenti restano da verificare.
- Farro con verdure e carciofi. Ingredienti da documentare per «Farro con verdure e carciofi»: Carciofo, Spelta. La verifica di tre fonti equivalenti resta aperta.
- Farro con zucca e funghi. Ingredienti da documentare per «Farro con zucca e funghi»: Zucca, Funghi cremini, Spelta. La verifica di tre fonti equivalenti resta aperta.
- Farro perlato con pomodoro. Ingredienti da documentare per «Farro perlato con pomodoro»: Pomodoro, Farro perlato. La verifica di tre fonti equivalenti resta aperta.
- Grano saraceno con carciofi. Ingredienti da documentare per «Grano saraceno con carciofi»: Carciofo, Grano saraceno. La verifica di tre fonti equivalenti resta aperta.
- Grano saraceno con funghi. Ingredienti da documentare per «Grano saraceno con funghi»: Funghi cremini, Grano saraceno, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Grano saraceno con zucca. Ingredienti da documentare per «Grano saraceno con zucca»: Zucca, Grano saraceno. La verifica di tre fonti equivalenti resta aperta.
- Lenticchie con pomodoro. Ingredienti da documentare per «Lenticchie con pomodoro»: Pomodoro, Lenticchie cotte, Cipolle. La verifica di tre fonti equivalenti resta aperta.
- Lenticchie in umido con carote. Ingredienti da documentare per «Lenticchie in umido con carote»: Carota, Lenticchie cotte, Cipolle. La verifica di tre fonti equivalenti resta aperta.
- Miglio con cavolo verza. Miglio e verza sono entrambi ingredienti portanti. Le fonti emerse preparano miglio con più verdure, oppure involtini farciti di miglio e lenticchie. Il riscontro non stabilisce la frequenza del primo semplice.
- Miglio con verdure. Ingredienti da documentare per «Miglio con verdure»: Zucchina, Carota, Miglio. La verifica di tre fonti equivalenti resta aperta.
- Orzo con cavolo rapa. Ingredienti da documentare per «Orzo con cavolo rapa»: Cavolo rapa, Orzo perlato. La verifica di tre fonti equivalenti resta aperta.
- Orzo con funghi e piselli. Ingredienti da documentare per «Orzo con funghi e piselli»: Funghi cremini, Piselli, Orzo perlato. La verifica di tre fonti equivalenti resta aperta.
- Orzo con pomodorini e rucola. Ingredienti da documentare per «Orzo con pomodorini e rucola»: Pomodoro, Orzo perlato, Rucola. La verifica di tre fonti equivalenti resta aperta.
- Orzo con rape. Ingredienti da documentare per «Orzo con rape»: Rape, Orzo perlato. La verifica di tre fonti equivalenti resta aperta.
- Orzo con taccole. Ingredienti da documentare per «Orzo con taccole»: Taccole, Orzo perlato. La verifica di tre fonti equivalenti resta aperta.
- Pasta al pomodoro e parmigiano. Ingredienti da documentare per «Pasta al pomodoro e parmigiano»: Pomodoro, Pasta secca, Parmigiano Reggiano. La verifica di tre fonti equivalenti resta aperta.
- Pasta con broccoli e peperoncino. Ingredienti da documentare per «Pasta con broccoli e peperoncino»: Broccoli, Pasta secca, Peperoncino fresco. La verifica di tre fonti equivalenti resta aperta.
- Pasta con fave e pecorino. Ingredienti da documentare per «Pasta con fave e pecorino»: Pasta secca, Fave secche, Pecorino. La verifica di tre fonti equivalenti resta aperta.
- Pasta con lenticchie rosse. Ingredienti da documentare per «Pasta con lenticchie rosse»: Pasta secca, Lenticchie rosse cotte. La verifica di tre fonti equivalenti resta aperta.
- Pasta con melanzane e peperoni. Ingredienti da documentare per «Pasta con melanzane e peperoni»: Melanzane, Pasta secca, Peperone giallo. La verifica di tre fonti equivalenti resta aperta.
- Pasta con melanzane e pomodoro. Ingredienti da documentare per «Pasta con melanzane e pomodoro»: Pomodoro, Melanzane, Pasta secca. La verifica di tre fonti equivalenti resta aperta.
- Pasta con polpo e pomodoro. Ingredienti da documentare per «Pasta con polpo e pomodoro»: Pomodoro, Polpo, Pasta secca. La verifica di tre fonti equivalenti resta aperta.
- Pasta con porri e pecorino. Ingredienti da documentare per «Pasta con porri e pecorino»: Porri, Pasta secca, Pecorino. La verifica di tre fonti equivalenti resta aperta.
- Pasta con scampi. Ingredienti da documentare per «Pasta con scampi»: Scampi, Pasta secca, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Pasta con seppie. Ingredienti da documentare per «Pasta con seppie»: Seppia, Pasta secca, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Pasta con zucchine e mandorle. Ingredienti da documentare per «Pasta con zucchine e mandorle»: Zucchina, Pasta secca, Mandorle. La verifica di tre fonti equivalenti resta aperta.
- Pasta integrale con broccoli. Ingredienti da documentare per «Pasta integrale con broccoli»: Broccoli, Pasta integrale. La verifica di tre fonti equivalenti resta aperta.
- Pasta integrale con melanzane. Ingredienti da documentare per «Pasta integrale con melanzane»: Melanzane, Pasta integrale. La verifica di tre fonti equivalenti resta aperta.
- Pasta integrale con petto di tacchino e broccoli. Ingredienti da documentare per «Pasta integrale con petto di tacchino e broccoli»: Broccoli, Petto di tacchino senza pelle, Pasta integrale. La verifica di tre fonti equivalenti resta aperta.
- Pasta integrale con pollo e pomodoro. Ingredienti da documentare per «Pasta integrale con pollo e pomodoro»: Petto di pollo, Pomodoro, Pasta integrale. La verifica di tre fonti equivalenti resta aperta.
- Pasta integrale con pollo e zucchine. Ingredienti da documentare per «Pasta integrale con pollo e zucchine»: Petto di pollo, Zucchina, Pasta integrale. La verifica di tre fonti equivalenti resta aperta.
- Pasta integrale con salmone e cavolo. Ingredienti da documentare per «Pasta integrale con salmone e cavolo»: Cavolo, Salmone, Pasta integrale. La verifica di tre fonti equivalenti resta aperta.
- Pasta integrale con tacchino macinato e broccoli. Ingredienti da documentare per «Pasta integrale con tacchino macinato e broccoli»: Broccoli, Tacchino macinato, Pasta integrale. La verifica di tre fonti equivalenti resta aperta.
- Polenta con verdure al forno. Ingredienti da documentare per «Polenta con verdure al forno»: Carota, Peperone rosso, Polenta cotta. La verifica di tre fonti equivalenti resta aperta.
- Riso basmati con verdure. Ingredienti da documentare per «Riso basmati con verdure»: Zucchina, Peperone giallo, Riso basmati. La verifica di tre fonti equivalenti resta aperta.
- Riso con carote e cipolla. Ingredienti da documentare per «Riso con carote e cipolla»: Carota, Riso bianco, Cipolle. La verifica di tre fonti equivalenti resta aperta.
- Riso con cavoletti. Ingredienti da documentare per «Riso con cavoletti»: Cavolini di Bruxelles, Riso bianco. La verifica di tre fonti equivalenti resta aperta.
- Riso con finocchi e arancia. Il binomio è documentato. Un risotto impiega finocchio e arancia; Cucchiaio aggiunge anche liquirizia. Il vecchio link alle crispelle di riso non è pertinente. Rimane da verificare una terza ricetta equivalente alla scheda.
- Riso con topinambur. Ingredienti da documentare per «Riso con topinambur»: Topinambur, Riso bianco. La verifica di tre fonti equivalenti resta aperta.
- Riso con valeriana e noci. Ingredienti da documentare per «Riso con valeriana e noci»: Riso bianco, Valeriana, Noci. La verifica di tre fonti equivalenti resta aperta.
- Riso con verdure. Ingredienti da documentare per «Riso con verdure»: Riso bianco, Cipolle, Carota. La verifica di tre fonti equivalenti resta aperta.
- Riso con zucca e funghi. Ingredienti da documentare per «Riso con zucca e funghi»: Zucca, Funghi cremini, Riso bianco, Cipolle. La verifica di tre fonti equivalenti resta aperta.
- Riso venere con gamberi. Due preparazioni semplici verificabili con riso Venere e gamberetti. Cookist aggiunge 300 g di zucchine e Sale&Pepe prepara una ricca insalata con altre cinque verdure. Terzo dominio per la versione semplice da verificare.
- Risotto agli scampi. Ingredienti da documentare per «Risotto agli scampi»: Scampi, Riso bianco, Vino bianco. La verifica di tre fonti equivalenti resta aperta.
- Uova con patate e verdura. Ingredienti da documentare per «Uova con patate e verdura»: Patate bianche, Broccoli, Uovo. La verifica di tre fonti equivalenti resta aperta.
- Acciughe marinate. Ingredienti da documentare per «Acciughe marinate»: Acciughe, Limone, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Borlotti con bietole al limone. Ingredienti da documentare per «Borlotti con bietole al limone»: Bietola, Fagioli borlotti, Succo di limone. La verifica di tre fonti equivalenti resta aperta.
- Borlotti con finocchi e arancia. Ingredienti da documentare per «Borlotti con finocchi e arancia»: Fagioli borlotti, Arancia, Finocchi, Succo di limone. La verifica di tre fonti equivalenti resta aperta.
- Borlotti con radicchio e cipolla. Ingredienti da documentare per «Borlotti con radicchio e cipolla»: Fagioli borlotti, Radicchio, Cipolle, Succo di limone. La verifica di tre fonti equivalenti resta aperta.
- Borlotti con sedano e carota. Ingredienti da documentare per «Borlotti con sedano e carota»: Fagioli borlotti, Carota, Sedano, Succo di limone. La verifica di tre fonti equivalenti resta aperta.
- Borlotti con verza e pomodorini. Ingredienti da documentare per «Borlotti con verza e pomodorini»: Fagioli borlotti, Cavolo verza, Pomodorini, Succo di limone. La verifica di tre fonti equivalenti resta aperta.
- Borlotti con zucchine al limone. Ingredienti da documentare per «Borlotti con zucchine al limone»: Fagioli borlotti, Zucchina, Succo di limone. La verifica di tre fonti equivalenti resta aperta.
- Branzino al forno con limone. Ingredienti da documentare per «Branzino al forno con limone»: Branzino, Patate bianche, Limone. La verifica di tre fonti equivalenti resta aperta.
- Branzino al limone in padella. Ingredienti da documentare per «Branzino al limone in padella»: Branzino, Cavolo verza, Limone. La verifica di tre fonti equivalenti resta aperta.
- Branzino all'acqua pazza. Ingredienti da documentare per «Branzino all'acqua pazza»: Pomodoro, Branzino, Aglio, Basilico fresco. La verifica di tre fonti equivalenti resta aperta.
- Branzino con carciofi. Ingredienti da documentare per «Branzino con carciofi»: Branzino, Carciofo, Limone. La verifica di tre fonti equivalenti resta aperta.
- Branzino e finocchi al forno. Ingredienti da documentare per «Branzino e finocchi al forno»: Finocchi, Branzino, Limone, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Branzino e zucchine in padella. Ingredienti da documentare per «Branzino e zucchine in padella»: Zucchina, Branzino, Limone, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Cannellini all'aceto rosso con cipolla e pomodorini. Ingredienti da documentare per «Cannellini all'aceto rosso con cipolla e pomodorini»: Fagioli cannellini, Pomodorini, Cipolla rossa, Aceto di vino rosso, Prezzemolo, Origano secco. La verifica di tre fonti equivalenti resta aperta.
- Cannellini con finocchi al limone. Ingredienti da documentare per «Cannellini con finocchi al limone»: Fagioli cannellini, Finocchi, Succo di limone. La verifica di tre fonti equivalenti resta aperta.
- Cannellini con passata e basilico. Ingredienti da documentare per «Cannellini con passata e basilico»: Fagioli cannellini, Passata di pomodoro, Succo di limone, Basilico fresco. La verifica di tre fonti equivalenti resta aperta.
- Cannellini con pomodorini e cipolla. Ingredienti da documentare per «Cannellini con pomodorini e cipolla»: Fagioli cannellini, Pomodorini, Cipolle, Succo di limone. La verifica di tre fonti equivalenti resta aperta.
- Cannellini con radicchio e cipollotto. Ingredienti da documentare per «Cannellini con radicchio e cipollotto»: Fagioli cannellini, Radicchio, Cipollotto, Succo di limone. La verifica di tre fonti equivalenti resta aperta.
- Cannellini con sedano e carota. Ingredienti da documentare per «Cannellini con sedano e carota»: Fagioli cannellini, Carota, Sedano, Succo di limone. La verifica di tre fonti equivalenti resta aperta.
- Cannellini con spinaci al limone. Ingredienti da documentare per «Cannellini con spinaci al limone»: Spinaci, Fagioli cannellini, Succo di limone. La verifica di tre fonti equivalenti resta aperta.
- Cannellini con zucchine e pomodorini. Ingredienti da documentare per «Cannellini con zucchine e pomodorini»: Fagioli cannellini, Zucchina, Pomodorini, Succo di limone. La verifica di tre fonti equivalenti resta aperta.
- Ceci arrostiti al timo con zucca e balsamico. Ingredienti da documentare per «Ceci arrostiti al timo con zucca e balsamico»: Zucca, Ceci in scatola, scolati e sciacquati, Aceto balsamico, Aglio, Timo fresco. La verifica di tre fonti equivalenti resta aperta.
- Ceci con bietole al limone. Ingredienti da documentare per «Ceci con bietole al limone»: Bietola, Ceci in scatola, scolati e sciacquati, Succo di limone. La verifica di tre fonti equivalenti resta aperta.
- Ceci con finocchi e pomodorini. Ingredienti da documentare per «Ceci con finocchi e pomodorini»: Ceci in scatola, scolati e sciacquati, Finocchi, Pomodorini, Succo di limone. La verifica di tre fonti equivalenti resta aperta.
- Ceci con peperoni e cipolla. Ingredienti da documentare per «Ceci con peperoni e cipolla»: Ceci in scatola, scolati e sciacquati, Peperone rosso, Cipolle, Succo di limone. La verifica di tre fonti equivalenti resta aperta.
- Ceci con rucola e carota. Ingredienti da documentare per «Ceci con rucola e carota»: Ceci in scatola, scolati e sciacquati, Carota, Rucola, Succo di limone. La verifica di tre fonti equivalenti resta aperta.
- Ceci con sedano e pomodorini. Ingredienti da documentare per «Ceci con sedano e pomodorini»: Ceci in scatola, scolati e sciacquati, Pomodorini, Sedano, Succo di limone. La verifica di tre fonti equivalenti resta aperta.
- Ceci con zucchine al limone. Ingredienti da documentare per «Ceci con zucchine al limone»: Ceci in scatola, scolati e sciacquati, Zucchina, Succo di limone. La verifica di tre fonti equivalenti resta aperta.
- Ceci e patate in umido. Ingredienti da documentare per «Ceci e patate in umido»: Ceci in scatola, scolati e sciacquati, Patate bianche, Passata di pomodoro, Cipolle, Aglio, Rosmarino. La verifica di tre fonti equivalenti resta aperta.
- Ceci e spinaci in padella. Ingredienti da documentare per «Ceci e spinaci in padella»: Spinaci, Ceci in scatola, scolati e sciacquati, Pomodoro, Limone, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Coniglio alle erbe. Ingredienti da documentare per «Coniglio alle erbe»: Coniglio, Carota, Cipolle, Aglio, Rosmarino, Salvia. La verifica di tre fonti equivalenti resta aperta.
- Fagioli con verdure. Ingredienti da documentare per «Fagioli con verdure»: Carota, Spinaci, Fagioli rossi in scatola, scolati e sciacquati. La verifica di tre fonti equivalenti resta aperta.
- Fagioli e cavolo riccio in padella. Ingredienti da documentare per «Fagioli e cavolo riccio in padella»: Cavolo riccio, Fagioli rossi, Pomodoro, Limone, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Fagioli rossi al rosmarino. Ingredienti da documentare per «Fagioli rossi al rosmarino»: Fagioli rossi, Pomodoro, Aglio, Rosmarino. La verifica di tre fonti equivalenti resta aperta.
- Fave e piselli alla menta con aceto bianco. Ingredienti da documentare per «Fave e piselli alla menta con aceto bianco»: Piselli, Fave, Cipollotto, Aceto di vino, Menta fresca, Scorza di limone. La verifica di tre fonti equivalenti resta aperta.
- Fettine di maiale in padella con salvia. Ingredienti da documentare per «Fettine di maiale in padella con salvia»: Lonza maiale magra, Succo di limone, Salvia. La verifica di tre fonti equivalenti resta aperta.
- Fettine di tacchino ai ferri. Ingredienti da documentare per «Fettine di tacchino ai ferri»: Petto di tacchino senza pelle, Succo di limone, Salvia. La verifica di tre fonti equivalenti resta aperta.
- Filetti di nasello in padella al limone. Ingredienti da documentare per «Filetti di nasello in padella al limone»: Nasello, Succo di limone, Prezzemolo. La verifica di tre fonti equivalenti resta aperta.
- Frittata di broccoli. Frittata di broccoli casalinga. Verificati broccoli e uova in due domini. Un terzo URL indicizzato è risultato inaccessibile.
- Frittata di spinaci e cipolla. Ingredienti da documentare per «Frittata di spinaci e cipolla»: Spinaci, Uovo, Cipolle. La verifica di tre fonti equivalenti resta aperta.
- Gamberetti in insalata. Ingredienti da documentare per «Gamberetti in insalata»: Gamberetti, Cetrioli, Rucola, Limone. La verifica di tre fonti equivalenti resta aperta.
- Gamberi con pomodorini. Ingredienti da documentare per «Gamberi con pomodorini»: Pomodoro, Gamberetti, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Gamberi con zucchine. Ingredienti da documentare per «Gamberi con zucchine»: Zucchina, Gamberetti. La verifica di tre fonti equivalenti resta aperta.
- Gamberi e finocchi. Ingredienti da documentare per «Gamberi e finocchi»: Finocchi, Gamberetti, Limone, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Gamberi e pomodorini in padella. Ingredienti da documentare per «Gamberi e pomodorini in padella»: Pomodoro, Gamberetti, Limone, Aglio, Basilico fresco. La verifica di tre fonti equivalenti resta aperta.
- Gamberi e zucchine in padella. Ingredienti da documentare per «Gamberi e zucchine in padella»: Zucchina, Gamberetti, Limone, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Hamburger di manzo in padella. Ingredienti da documentare per «Hamburger di manzo in padella»: Carne macinata di manzo. La verifica di tre fonti equivalenti resta aperta.
- Insalata di lenticchie con sedano e carote. Ingredienti da documentare per «Insalata di lenticchie con sedano e carote»: Lenticchie cotte, Carota, Sedano, Cipolle, Prezzemolo. La verifica di tre fonti equivalenti resta aperta.
- Insalata di uova e verdure. Ingredienti da documentare per «Insalata di uova e verdure»: Pomodoro, Cetrioli, Uovo, Rucola, Limone. La verifica di tre fonti equivalenti resta aperta.
- Insalata tiepida di borlotti con cipolla rossa. Ingredienti da documentare per «Insalata tiepida di borlotti con cipolla rossa»: Fagioli borlotti, Cipolla rossa, Sedano, Prezzemolo. La verifica di tre fonti equivalenti resta aperta.
- Involtini di tacchino leggeri. Ingredienti da documentare per «Involtini di tacchino leggeri»: Spinaci, Petto di tacchino senza pelle, Pomodoro, Ricotta, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Involtini di verza ripieni di riso e fagioli. Ingredienti da documentare per «Involtini di verza ripieni di riso e fagioli»: Cavolo verza, Riso integrale cotto, Fagioli cannellini, Passata di pomodoro, Carota, Cipolle, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Lenticchie con bietole al limone. Ingredienti da documentare per «Lenticchie con bietole al limone»: Bietola, Lenticchie cotte, Succo di limone. La verifica di tre fonti equivalenti resta aperta.
- Lenticchie con carote al rosmarino. Ingredienti da documentare per «Lenticchie con carote al rosmarino»: Lenticchie cotte, Carota, Succo di limone, Rosmarino. La verifica di tre fonti equivalenti resta aperta.
- Lenticchie con finocchi e limone. Ingredienti da documentare per «Lenticchie con finocchi e limone»: Lenticchie cotte, Finocchi, Succo di limone. La verifica di tre fonti equivalenti resta aperta.
- Lenticchie con peperoni e carota. Ingredienti da documentare per «Lenticchie con peperoni e carota»: Lenticchie cotte, Peperone rosso, Carota, Succo di limone. La verifica di tre fonti equivalenti resta aperta.
- Lenticchie con pomodori e cetrioli. Ingredienti da documentare per «Lenticchie con pomodori e cetrioli»: Lenticchie cotte, Pomodoro, Cetrioli, Succo di limone. La verifica di tre fonti equivalenti resta aperta.
- Lenticchie con radicchio e cipollotto. Ingredienti da documentare per «Lenticchie con radicchio e cipollotto»: Lenticchie cotte, Radicchio, Cipollotto, Succo di limone. La verifica di tre fonti equivalenti resta aperta.
- Lenticchie con rucola e pomodorini. Ingredienti da documentare per «Lenticchie con rucola e pomodorini»: Lenticchie cotte, Pomodorini, Rucola, Succo di limone. La verifica di tre fonti equivalenti resta aperta.
- Lenticchie e spinaci in padella. Ingredienti da documentare per «Lenticchie e spinaci in padella»: Spinaci, Lenticchie cotte, Pomodoro, Carota, Cipolle, Limone, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Lenticchie saltate con pomodorini e aglio. Ingredienti da documentare per «Lenticchie saltate con pomodorini e aglio»: Lenticchie cotte, Pomodorini, Aglio, Prezzemolo. La verifica di tre fonti equivalenti resta aperta.
- Lonza di maiale con verdure. Ingredienti da documentare per «Lonza di maiale con verdure»: Zucchina, Lonza di maiale, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Maiale al finocchio in padella. Ingredienti da documentare per «Maiale al finocchio in padella»: Finocchi, Lonza di maiale, Limone, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Maiale e mele in padella. Ingredienti da documentare per «Maiale e mele in padella»: Mela, Cavolo verza, Lonza di maiale, Timo fresco. La verifica di tre fonti equivalenti resta aperta.
- Manzo con cavoletti. Ingredienti da documentare per «Manzo con cavoletti»: Cavolini di Bruxelles, Carne macinata di manzo, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Manzo magro al forno con zucca delicata e salvia. Ingredienti da documentare per «Manzo magro al forno con zucca delicata e salvia»: Manzo magro, Zucca delicata, Aglio, Salvia. La verifica di tre fonti equivalenti resta aperta.
- Melanzane al forno con mozzarella. La scheda associa melanzane, pomodoro e mozzarella. Aperta la preparazione al forno di Cookist. Le versioni in forma di parmigiana prevedono assemblaggio e lavorazione differenti.
- Melanzane ripiene al forno. La scheda farcisce le melanzane con riso e pomodoro. Cookist documenta la variante con riso. La ricetta di Cucchiaio usa mollica, capperi e acciughe. Tre conferme per il ripieno effettivo restano da accertare.
- Merluzzo con carciofi. Ingredienti da documentare per «Merluzzo con carciofi»: Carciofo, Merluzzo. La verifica di tre fonti equivalenti resta aperta.
- Merluzzo con cavolo riccio. Ingredienti da documentare per «Merluzzo con cavolo riccio»: Cavolo riccio, Merluzzo, Limone, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Merluzzo con due contorni. Ingredienti da documentare per «Merluzzo con due contorni»: Broccoli, Cavolfiore, Merluzzo. La verifica di tre fonti equivalenti resta aperta.
- Merluzzo con indivia e timo. Ingredienti da documentare per «Merluzzo con indivia e timo»: Merluzzo, Indivia, Timo fresco. La verifica di tre fonti equivalenti resta aperta.
- Merluzzo con rape rosse e salvia. Ingredienti da documentare per «Merluzzo con rape rosse e salvia»: Merluzzo, Rape rosse, Salvia. La verifica di tre fonti equivalenti resta aperta.
- Merluzzo con scarola e timo. Ingredienti da documentare per «Merluzzo con scarola e timo»: Merluzzo, Scarola, Timo fresco. La verifica di tre fonti equivalenti resta aperta.
- Merluzzo e broccoli al forno. Ingredienti da documentare per «Merluzzo e broccoli al forno»: Broccoli, Merluzzo, Limone, Aglio, Timo fresco. La verifica di tre fonti equivalenti resta aperta.
- Merluzzo e finocchi in padella. Ingredienti da documentare per «Merluzzo e finocchi in padella»: Finocchi, Merluzzo, Limone, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Merluzzo e pomodorini in padella. Ingredienti da documentare per «Merluzzo e pomodorini in padella»: Pomodoro, Merluzzo, Aglio, Basilico fresco. La verifica di tre fonti equivalenti resta aperta.
- Merluzzo in padella al limone. Ingredienti da documentare per «Merluzzo in padella al limone»: Merluzzo, Spinaci, Limone, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Nasello al forno. Ingredienti da documentare per «Nasello al forno»: Nasello, Patate bianche, Limone, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Orata al forno con finocchi. Ingredienti da documentare per «Orata al forno con finocchi»: Finocchi, Orata, Limone, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Orata al forno con pomodorini. Ingredienti da documentare per «Orata al forno con pomodorini»: Orata, Pomodoro, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Orata alla griglia. Ingredienti da documentare per «Orata alla griglia»: Orata, Finocchi, Limone. La verifica di tre fonti equivalenti resta aperta.
- Orata e verdure al forno. Ingredienti da documentare per «Orata e verdure al forno»: Orata, Zucchina, Pomodoro, Limone, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Orata e zucchine in padella. Ingredienti da documentare per «Orata e zucchine in padella»: Zucchina, Orata, Limone, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Pecorino con fave. Ingredienti da documentare per «Pecorino con fave»: Fave, Pecorino. La verifica di tre fonti equivalenti resta aperta.
- Peperonata con uova. Ingredienti da documentare per «Peperonata con uova»: Peperone giallo, Pomodoro, Uovo, Cipolle. La verifica di tre fonti equivalenti resta aperta.
- Petto di tacchino al forno con peperone rosso e salvia. Ingredienti da documentare per «Petto di tacchino al forno con peperone rosso e salvia»: Petto di tacchino senza pelle, Peperone rosso, Aglio, Salvia. La verifica di tre fonti equivalenti resta aperta.
- Petto di tacchino al timo. Ingredienti da documentare per «Petto di tacchino al timo»: Petto di tacchino senza pelle, Carota, Timo fresco. La verifica di tre fonti equivalenti resta aperta.
- Petto di tacchino con cavolo. Ingredienti da documentare per «Petto di tacchino con cavolo»: Cavolo, Petto di tacchino senza pelle. La verifica di tre fonti equivalenti resta aperta.
- Piselli e uova alla romana. Ingredienti da documentare per «Piselli e uova alla romana»: Piselli surgelati, Uovo, Cipolle, Prezzemolo. La verifica di tre fonti equivalenti resta aperta.
- Platessa con porro e maggiorana. Ingredienti da documentare per «Platessa con porro e maggiorana»: Platessa, Porro, Maggiorana. La verifica di tre fonti equivalenti resta aperta.
- Platessa con porro e timo. Ingredienti da documentare per «Platessa con porro e timo»: Platessa, Porro, Timo fresco. La verifica di tre fonti equivalenti resta aperta.
- Platessa con rape rosse e maggiorana. Ingredienti da documentare per «Platessa con rape rosse e maggiorana»: Platessa, Rape rosse, Maggiorana. La verifica di tre fonti equivalenti resta aperta.
- Platessa con rape rosse e rosmarino. Ingredienti da documentare per «Platessa con rape rosse e rosmarino»: Platessa, Rape rosse, Rosmarino. La verifica di tre fonti equivalenti resta aperta.
- Platessa con scarola e maggiorana. Ingredienti da documentare per «Platessa con scarola e maggiorana»: Platessa, Scarola, Maggiorana. La verifica di tre fonti equivalenti resta aperta.
- Pollo al forno con rapa e salvia. Ingredienti da documentare per «Pollo al forno con rapa e salvia»: Petto di pollo, Rapa, Aglio, Salvia. La verifica di tre fonti equivalenti resta aperta.
- Pollo al limone e spinaci. Ingredienti da documentare per «Pollo al limone e spinaci»: Spinaci, Petto di pollo, Limone, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Pollo alla griglia con rosmarino. Ingredienti da documentare per «Pollo alla griglia con rosmarino»: Petto di pollo, Zucchina, Limone, Rosmarino. La verifica di tre fonti equivalenti resta aperta.
- Pollo alle erbe con broccoli. Ingredienti da documentare per «Pollo alle erbe con broccoli»: Broccoli, Petto di pollo, Limone, Aglio, Timo fresco. La verifica di tre fonti equivalenti resta aperta.
- Pollo con funghi. Ingredienti da documentare per «Pollo con funghi»: Funghi cremini, Petto di pollo. La verifica di tre fonti equivalenti resta aperta.
- Pollo coscia al forno con patate. Ingredienti da documentare per «Pollo coscia al forno con patate»: Patate bianche, Coscia di pollo, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Pollo coscia con cavolo verza. Ingredienti da documentare per «Pollo coscia con cavolo verza»: Cavolo verza, Coscia di pollo, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Pollo e broccoli al forno. Ingredienti da documentare per «Pollo e broccoli al forno»: Broccoli, Petto di pollo, Limone, Aglio, Timo fresco. La verifica di tre fonti equivalenti resta aperta.
- Pollo e carciofi in padella. Ingredienti da documentare per «Pollo e carciofi in padella»: Carciofo, Petto di pollo, Limone, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Pollo e peperoni in padella. Pollo e peperoni in padella compaiono su due pagine aperte con ingredienti verificabili. Resta da controllare il terzo dominio per la versione con petto di pollo e cipolla.
- Pollo e pomodori in padella. Ingredienti da documentare per «Pollo e pomodori in padella»: Pomodoro, Petto di pollo, Aglio, Basilico fresco. La verifica di tre fonti equivalenti resta aperta.
- Pollo e zucchine alla griglia. Ingredienti da documentare per «Pollo e zucchine alla griglia»: Zucchina, Petto di pollo, Limone, Rosmarino. La verifica di tre fonti equivalenti resta aperta.
- Polpette di ceci. Ingredienti da documentare per «Polpette di ceci»: Ceci in scatola, scolati e sciacquati, Cipolle, Farina di ceci, Aglio, Prezzemolo. La verifica di tre fonti equivalenti resta aperta.
- Polpette di lenticchie al forno con farina di ceci. Ingredienti da documentare per «Polpette di lenticchie al forno con farina di ceci»: Lenticchie cotte, Cipolle, Farina di ceci, Prezzemolo. La verifica di tre fonti equivalenti resta aperta.
- Polpette di lenticchie in padella. Ingredienti da documentare per «Polpette di lenticchie in padella»: Lenticchie cotte, Farina di ceci, Cipolle, Aglio, Prezzemolo. La verifica di tre fonti equivalenti resta aperta.
- Rombo al cartoccio. Ingredienti da documentare per «Rombo al cartoccio»: Rombo, Zucchina, Carota, Limone. La verifica di tre fonti equivalenti resta aperta.
- Salmone con cavolfiore. Ingredienti da documentare per «Salmone con cavolfiore»: Salmone, Cavolfiore. La verifica di tre fonti equivalenti resta aperta.
- Salmone con due contorni. Ingredienti da documentare per «Salmone con due contorni»: Carota, Cavolfiore, Salmone. La verifica di tre fonti equivalenti resta aperta.
- Salmone con zucca. Ingredienti da documentare per «Salmone con zucca»: Zucca, Salmone. La verifica di tre fonti equivalenti resta aperta.
- Salmone e cavolo verza. Ingredienti da documentare per «Salmone e cavolo verza»: Cavolo verza, Salmone, Limone, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Salmone selvaggio al forno con fagiolini e salvia. Ingredienti da documentare per «Salmone selvaggio al forno con fagiolini e salvia»: Fagiolini, Salmone selvaggio, Aglio, Salvia. La verifica di tre fonti equivalenti resta aperta.
- Sardine e finocchi in padella. Ingredienti da documentare per «Sardine e finocchi in padella»: Finocchi, Sardine, Limone, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Sardine e pomodori in padella. Ingredienti da documentare per «Sardine e pomodori in padella»: Pomodoro, Sardine, Limone, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Sardine gratinate veloci. Ingredienti da documentare per «Sardine gratinate veloci»: Sardine, Broccoli, Pangrattato, Limone. La verifica di tre fonti equivalenti resta aperta.
- Scaloppine di pollo al limone. Ingredienti da documentare per «Scaloppine di pollo al limone»: Petto di pollo, Succo di limone, Farina 00. La verifica di tre fonti equivalenti resta aperta.
- Scaloppine di pollo al limone (senza glutine). Ingredienti da documentare per «Scaloppine di pollo al limone (senza glutine)»: Petto di pollo, Succo di limone, Farina di riso. La verifica di tre fonti equivalenti resta aperta.
- Seppie in umido. Ingredienti da documentare per «Seppie in umido»: Pomodoro, Seppia, Spinaci, Aglio, Basilico fresco. La verifica di tre fonti equivalenti resta aperta.
- Sformato di zucca. Ingredienti da documentare per «Sformato di zucca»: Zucca delicata, Uovo, Parmigiano, Pangrattato. La verifica di tre fonti equivalenti resta aperta.
- Sgombro e patate al forno. Ingredienti da documentare per «Sgombro e patate al forno»: Patate bianche, Sgombro, Limone, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Sgombro e rucola. Ingredienti da documentare per «Sgombro e rucola»: Sgombro, Rucola, Limone. La verifica di tre fonti equivalenti resta aperta.
- Sgombro in agrodolce. Ingredienti da documentare per «Sgombro in agrodolce»: Cipolle, Sgombro, Aceto di vino. La verifica di tre fonti equivalenti resta aperta.
- Spinaci e uova in padella. Ingredienti da documentare per «Spinaci e uova in padella»: Spinaci, Uovo, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Tacchino ai funghi. Ingredienti da documentare per «Tacchino ai funghi»: Funghi cremini, Petto di tacchino senza pelle, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Tacchino alla pizzaiola. Ingredienti da documentare per «Tacchino alla pizzaiola»: Pomodoro, Petto di tacchino senza pelle, Aglio, Basilico fresco. La verifica di tre fonti equivalenti resta aperta.
- Tacchino con porri. Ingredienti da documentare per «Tacchino con porri»: Porri, Petto di tacchino senza pelle. La verifica di tre fonti equivalenti resta aperta.
- Tacchino e carciofi in padella. Ingredienti da documentare per «Tacchino e carciofi in padella»: Carciofo, Petto di tacchino senza pelle, Limone, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Tacchino e melanzane in padella. Il nome nella fotografia dopo indica zucchine. La lista ingredienti prima contiene tacchino, melanzane e pomodoro. Controllare la coerenza nella versione successiva. La verifica di tre fonti equivalenti resta aperta.
- Tacchino e verza in padella. Ingredienti da documentare per «Tacchino e verza in padella»: Cavolo verza, Petto di tacchino senza pelle, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Tofu in padella con zucchine. Ingredienti da documentare per «Tofu in padella con zucchine»: Tofu sodo, Zucchina, Aglio, Prezzemolo. La verifica di tre fonti equivalenti resta aperta.
- Tonno con fagioli. Ingredienti da documentare per «Tonno con fagioli»: Fagioli rossi, Tonno in scatola. La verifica di tre fonti equivalenti resta aperta.
- Tonno e fagioli con rucola. Ingredienti da documentare per «Tonno e fagioli con rucola»: Tonno in scatola, Fagioli rossi, Rucola, Cipolle, Limone. La verifica di tre fonti equivalenti resta aperta.
- Tonno fresco alla siciliana. Ingredienti da documentare per «Tonno fresco alla siciliana»: Cipolle, Tonno fresco, Pomodoro, Limone. La verifica di tre fonti equivalenti resta aperta.
- Tonno fresco con friselle. Ingredienti da documentare per «Tonno fresco con friselle»: Tonno fresco, Pomodoro, Friselle. La verifica di tre fonti equivalenti resta aperta.
- Tonno fresco e pomodorini. Ingredienti da documentare per «Tonno fresco e pomodorini»: Pomodoro, Tonno fresco, Aglio, Basilico fresco. La verifica di tre fonti equivalenti resta aperta.
- Trancio di platessa al cartoccio veloce. Ingredienti da documentare per «Trancio di platessa al cartoccio veloce»: Platessa, Pomodorini, Succo di limone, Prezzemolo. La verifica di tre fonti equivalenti resta aperta.
- Trota al forno con asparagi. Ingredienti da documentare per «Trota al forno con asparagi»: Trota, Asparagi. La verifica di tre fonti equivalenti resta aperta.
- Trota con finocchi. Ingredienti da documentare per «Trota con finocchi»: Trota, Finocchi. La verifica di tre fonti equivalenti resta aperta.
- Uova e broccoli in padella. Ingredienti da documentare per «Uova e broccoli in padella»: Broccoli, Uovo, Limone, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Uova e cavolo verza. Ingredienti da documentare per «Uova e cavolo verza»: Cavolo verza, Uovo, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Uova e peperoni in padella. Ingredienti da documentare per «Uova e peperoni in padella»: Peperone giallo, Pomodoro, Uovo, Cipolle, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Uova sode con insalata di pomodori. Ingredienti da documentare per «Uova sode con insalata di pomodori»: Pomodoro, Uovo, Basilico fresco. La verifica di tre fonti equivalenti resta aperta.
- Verza e fagioli in umido. Ingredienti da documentare per «Verza e fagioli in umido»: Cavolo verza, Fagioli cannellini, Passata di pomodoro, Cipolle, Aglio, Salvia. La verifica di tre fonti equivalenti resta aperta.
- Vitello ai funghi. Ingredienti da documentare per «Vitello ai funghi»: Funghi cremini, Vitello, Limone, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Vitello al limone. Ingredienti da documentare per «Vitello al limone»: Broccoli, Vitello, Rucola, Limone. La verifica di tre fonti equivalenti resta aperta.
- Vitello con funghi. Ingredienti da documentare per «Vitello con funghi»: Funghi cremini, Vitello, Limone. La verifica di tre fonti equivalenti resta aperta.
- Vitello e zucchine in padella. Ingredienti da documentare per «Vitello e zucchine in padella»: Zucchina, Vitello, Limone, Aglio. La verifica di tre fonti equivalenti resta aperta.
- Vitello magro con cavolini di Bruxelles e rosmarino. Ingredienti da documentare per «Vitello magro con cavolini di Bruxelles e rosmarino»: Cavolini di Bruxelles, Vitello magro, Rosmarino. La verifica di tre fonti equivalenti resta aperta.
- Vitello magro con indivia e timo. Ingredienti da documentare per «Vitello magro con indivia e timo»: Vitello magro, Indivia, Timo fresco. La verifica di tre fonti equivalenti resta aperta.
- Vitello magro con rape rosse e maggiorana. Ingredienti da documentare per «Vitello magro con rape rosse e maggiorana»: Rape rosse, Vitello magro, Maggiorana. La verifica di tre fonti equivalenti resta aperta.
- Vitello magro con scarola e salvia. Ingredienti da documentare per «Vitello magro con scarola e salvia»: Vitello magro, Scarola, Salvia. La verifica di tre fonti equivalenti resta aperta.
- Zucca e ceci in umido. Ingredienti da documentare per «Zucca e ceci in umido»: Ceci in scatola, scolati e sciacquati, Zucca delicata, Passata di pomodoro, Cipolle, Aglio, Rosmarino. La verifica di tre fonti equivalenti resta aperta.
- Zuppa di lenticchie. Ingredienti da documentare per «Zuppa di lenticchie»: Pomodoro, Carota, Cipolle, Lenticchie cotte, Aglio, Rosmarino. La verifica di tre fonti equivalenti resta aperta.
- 2 fette biscottate con marmellata. Fette biscottate, Marmellata. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Albicocche e cioccolato fondente. Albicocche, Cioccolato fondente. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Albicocche e mandorle. Albicocche, Mandorle. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Albicocche secche e mandorle. Albicocche secche, Mandorle. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Anacardi. Anacardi. Alimento consumato tal quale. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Ananas con mandorle. Ananas, Mandorle. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Ananas fresco. Ananas. Alimento consumato tal quale. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Anguria fresca. Anguria. Alimento consumato tal quale. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Arancia e cioccolato fondente. Arancia, Cioccolato fondente. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Arancia e mandorle. Arancia, Mandorle. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Banana e cioccolato fondente. Banana, Cioccolato fondente. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Banana e mandorle. Banana, Mandorle. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Banana e noci. Banana, Noci. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Cachi e cioccolato fondente. Cachi, Cioccolato fondente. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Cachi e noci. Cachi, Noci. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Ciliegie e yogurt. Yogurt bianco, Ciliegie. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Ciliegie fresche. Ciliegie. Alimento consumato tal quale. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Clementine. Clementine. Alimento consumato tal quale. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Datteri. Datteri. Alimento consumato tal quale. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Fichi secchi. Fichi secchi. Alimento consumato tal quale. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Frutta secca mista (mandorle e noci). Mandorle, Noci. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Hummus con verdure. Carota, Hummus. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Kiwi e yogurt. Kiwi, Yogurt bianco. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Lamponi freschi. Lamponi. Alimento consumato tal quale. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Mela e cioccolato fondente. Mela, Cioccolato fondente. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Mela e mandorle. Mela, Mandorle. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Melagrana. Melograno. Alimento consumato tal quale. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Melone fresco. Melone. Alimento consumato tal quale. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Mirtilli freschi. Mirtilli. Alimento consumato tal quale. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- More fresche. More. Alimento consumato tal quale. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Nocciole. Nocciole. Alimento consumato tal quale. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Pera e noci. Pera, Noci. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Pera e yogurt. Pera, Yogurt bianco. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Pesche e cioccolato fondente. Pesche, Cioccolato fondente. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Pesche fresche. Pesche. Alimento consumato tal quale. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Pistacchi. Pistacchio. Alimento consumato tal quale. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Prugne e noci. Prugna, Noci. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Prugne fresche. Prugna. Alimento consumato tal quale. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Savoiardi con caffè. Caffè espresso, Savoiardi. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Uva e cioccolato fondente. Uva, Cioccolato fondente. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Uva e mandorle. Uva, Mandorle. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Uvetta e noci. Uvetta, Noci. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Yogurt con cioccolato e fragole. Yogurt bianco, Fragole, Cioccolato fondente. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Yogurt con prugne e mandorle. Yogurt bianco, Prugna, Mandorle. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Yogurt e arancia. Arancia, Yogurt bianco. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Yogurt e kiwi. Kiwi, Yogurt bianco. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Yogurt e mela. Mela, Yogurt bianco. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Yogurt e noci. Yogurt bianco, Noci. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.

</details>

## Dolci (36)

### A. OK così (1)

[Elenco e prove nel CSV](revisione-piatti-normali.csv)

### B. Nome da semplificare (0)


### C. Da correggere (1)

- Mela cotta con cannella → Aggiungere cannella oppure chiamare il dolce «Mela cotta».. Il nome promette cannella, mentre figurano solo mela e zucchero. Le ricette delle mele cotte documentano l’aggiunta di cannella. [Ricetta 1](https://www.cucchiaio.it/ricetta/mele-cotte/), [Ricetta 2](https://www.cookist.it/mele-cotte-la-ricetta/)

### D. Da togliere o verificare (34)

- Savoiardi con albicocche. Nella fotografia successiva il nome promette una crostatina. Tra albicocche, savoiardi e zucchero manca la base da crostata. Verificare il procedimento per una correzione.

<details>
<summary>Verifiche da completare</summary>

- Banana con cioccolato fondente fuso. Ingredienti da documentare per «Banana con cioccolato fondente fuso»: Banana, Cioccolato fondente. La verifica di tre fonti equivalenti resta aperta.
- Budino al cacao. Latte, cacao e zucchero non documentano un addensante per il budino. La verifica di tre fonti equivalenti resta aperta.
- Budino al miele e cannella. La scheda contiene latte, miele e cannella. Verificare la tecnica di addensamento del budino. La verifica di tre fonti equivalenti resta aperta.
- Budino di banana. Verificare la consistenza del budino con banana, latte e zucchero, senza gelificante. La verifica di tre fonti equivalenti resta aperta.
- Budino di pesche. Pesche, latte e zucchero. Verificare la tecnica di addensamento prima di validare il nome budino. La verifica di tre fonti equivalenti resta aperta.
- Cachi con mascarpone. Ingredienti da documentare per «Cachi con mascarpone»: Cachi, Mascarpone. La verifica di tre fonti equivalenti resta aperta.
- Ciliegie al forno. Ingredienti da documentare per «Ciliegie al forno»: Ciliegie, Zucchero. La verifica di tre fonti equivalenti resta aperta.
- Cioccolato fondente. Ingredienti da documentare per «Cioccolato fondente»: Cioccolato fondente. La verifica di tre fonti equivalenti resta aperta.
- Composta di more. Ingredienti da documentare per «Composta di more»: More, Zucchero. La verifica di tre fonti equivalenti resta aperta.
- Composta di prugne. Ingredienti da documentare per «Composta di prugne»: Prugna, Zucchero. La verifica di tre fonti equivalenti resta aperta.
- Composta di prugne e cannella. Ingredienti da documentare per «Composta di prugne e cannella»: Prugna, Zucchero, Cannella. La verifica di tre fonti equivalenti resta aperta.
- Coppa di mirtilli e yogurt. Yogurt bianco, Mirtilli, Miele. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Coppa gelato con frutta. Ingredienti da documentare per «Coppa gelato con frutta»: Gelato alla vaniglia, Ananas, Fragole. La verifica di tre fonti equivalenti resta aperta.
- Crema al cioccolato. Yogurt bianco, Cioccolato fondente. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Crema di ricotta e cacao. Ingredienti da documentare per «Crema di ricotta e cacao»: Ricotta, Cacao in polvere, Zucchero. La verifica di tre fonti equivalenti resta aperta.
- Datteri ripieni di mascarpone. Ingredienti da documentare per «Datteri ripieni di mascarpone»: Datteri, Mascarpone. La verifica di tre fonti equivalenti resta aperta.
- Frittelle di banana. Ingredienti da documentare per «Frittelle di banana»: Banana, Farina 00, Uovo. La verifica di tre fonti equivalenti resta aperta.
- Gelato alla fragola. Si usano gelato alla vaniglia e fragole fresche. Il titolo suggerisce invece gelato di fragola. La verifica di tre fonti equivalenti resta aperta.
- Kiwi con miele e mandorle. Ingredienti da documentare per «Kiwi con miele e mandorle»: Kiwi, Mandorle, Miele. La verifica di tre fonti equivalenti resta aperta.
- Macedonia con mandorle. Ingredienti da documentare per «Macedonia con mandorle»: Kiwi, Mela, Pera, Mandorle, Zucchero. La verifica di tre fonti equivalenti resta aperta.
- Macedonia con melagrana. Ingredienti da documentare per «Macedonia con melagrana»: Arancia, Melograno, Zucchero. La verifica di tre fonti equivalenti resta aperta.
- Macedonia con pesche e albicocche. Ingredienti da documentare per «Macedonia con pesche e albicocche»: Albicocche, Pesche, Zucchero. La verifica di tre fonti equivalenti resta aperta.
- Macedonia con uva e ananas. Ingredienti da documentare per «Macedonia con uva e ananas»: Ananas, Uva, Zucchero. La verifica di tre fonti equivalenti resta aperta.
- Macedonia di anguria e melone. Ingredienti da documentare per «Macedonia di anguria e melone»: Anguria, Melone, Zucchero. La verifica di tre fonti equivalenti resta aperta.
- Macedonia di frutta. Ingredienti da documentare per «Macedonia di frutta»: Kiwi, Mela, Pera, Zucchero. La verifica di tre fonti equivalenti resta aperta.
- Mele al forno con noci. Ingredienti da documentare per «Mele al forno con noci»: Mela, Noci, Zucchero. La verifica di tre fonti equivalenti resta aperta.
- Pere al forno. Ingredienti da documentare per «Pere al forno»: Pera, Marmellata. La verifica di tre fonti equivalenti resta aperta.
- Pesche con zucchero. Ingredienti da documentare per «Pesche con zucchero»: Pesche, Zucchero. La verifica di tre fonti equivalenti resta aperta.
- Savoiardi con mele. Nella fotografia successiva i savoiardi con mele sono chiamati torta. Verificare se il procedimento giustifica questa denominazione. La verifica di tre fonti equivalenti resta aperta.
- Yogurt con cioccolato fondente e noci. Yogurt bianco, Cioccolato fondente, Noci. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Yogurt con composta di prugne. Yogurt bianco, Prugna, Zucchero. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Yogurt con fichi secchi. Yogurt bianco, Fichi secchi. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.
- Yogurt con miele e mandorle. Yogurt bianco, Mandorle, Miele. La scheda descrive una preparazione semplice. Il requisito di tre ricette penalizza alimenti e abbinamenti serviti senza una vera ricetta. La verifica di tre fonti equivalenti resta aperta.

</details>

## Correzioni del 6 dicembre

Le due fotografie locali hanno gli stessi riscontri per questi punti. Il CSV riporta gli ID e le modifiche previste dall’overlay dove presenti.

- Amido scondito, elenco della migrazione (5).
- Lupini (2).
- Pane a colazione (14).
- Olio nello yogurt (2).
- Pane a colazione, eccezione uova strapazzate (1).
- Granchio (1).
- Crescione (5).
- Anatra (3).
- Quaglia (4).
- Capesante (1).
- Cocco fresco (1).

I due piatti con lupini non entrano nel caricamento Python. Il filtro del modello AB sui prodotti classificati come pane intercetta anche le uova strapazzate con pane, previste come eccezione. Le friselle a colazione non risultano intercettate da quel filtro. L’audit non ha trovato halibut, aringa, anguilla, astice, aneto, senape, cumino, avena salata, farro con hummus o crêpes nei piatti al filtro Italia.

## Disponibilità per il generatore

Conteggi dopo il filtro Python sui candidati di ciascuna fotografia. Pranzo e cena partono dallo stesso insieme di primi, secondi e contorni. I conteggi per proteina includono anche piatti senza ruolo di proteina principale. La disponibilità per profilo richiede poi i filtri individuali.

### 2026-12-06-allergeni.json

| Voce | Attuale | Senza tutti i D | Senza i D con motivazione concreta |
|---|---:|---:|---:|
| Carne bianca | 41 | 3 | 34 |
| Carne rossa | 20 | 2 | 17 |
| Formaggio | 43 | 10 | 41 |
| Legumi | 68 | 8 | 68 |
| Pesce | 82 | 16 | 78 |
| Uova | 22 | 8 | 22 |
| Cena | 370 | 70 | 349 |
| Colazione | 59 | 6 | 46 |
| Pranzo | 370 | 70 | 349 |
| Spuntino | 52 | 4 | 51 |
| Contorno | 102 | 29 | 96 |
| Primo | 66 | 9 | 64 |
| Secondo | 202 | 32 | 189 |
| Carne bianca (ruolo di proteina principale) | 41 | 3 | 34 |
| Carne rossa (ruolo di proteina principale) | 20 | 2 | 17 |
| Formaggio (ruolo di proteina principale) | 1 | 0 | 1 |
| Legumi (ruolo di proteina principale) | 59 | 7 | 59 |
| Pesce (ruolo di proteina principale) | 82 | 16 | 78 |
| Uova (ruolo di proteina principale) | 19 | 7 | 19 |

### 2026-12-10-dopo.json

| Voce | Attuale | Senza tutti i D | Senza i D con motivazione concreta |
|---|---:|---:|---:|
| Carne bianca | 41 | 3 | 34 |
| Carne rossa | 20 | 2 | 17 |
| Formaggio | 43 | 10 | 41 |
| Legumi | 68 | 8 | 68 |
| Pesce | 82 | 16 | 78 |
| Uova | 22 | 8 | 22 |
| Cena | 368 | 70 | 347 |
| Colazione | 59 | 6 | 46 |
| Pranzo | 368 | 70 | 347 |
| Spuntino | 52 | 4 | 51 |
| Contorno | 102 | 29 | 96 |
| Primo | 64 | 9 | 62 |
| Secondo | 202 | 32 | 189 |
| Carne bianca (ruolo di proteina principale) | 41 | 3 | 34 |
| Carne rossa (ruolo di proteina principale) | 20 | 2 | 17 |
| Formaggio (ruolo di proteina principale) | 1 | 0 | 1 |
| Legumi (ruolo di proteina principale) | 59 | 7 | 59 |
| Pesce (ruolo di proteina principale) | 82 | 16 | 78 |
| Uova (ruolo di proteina principale) | 19 | 7 | 19 |
