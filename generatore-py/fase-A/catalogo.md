# Parte 0.3 — audit del catalogo italiano

Fotografia diretta in sola lettura del2026-11-04T22:55:54.193257+00:00;487piatti con mercati contenente it;215alimenti distinti. Nessuna modifica ai dati. Il perimetro mercato it è il denominatore più ampio;il generatore aggiunge il filtroItalia/generici neutri.

I conteggi seguenti contano segnalazioni;lo stesso piatto può comparire in più classi.I difetti di numero/campi sono deterministici;per titolo,plausibilità tempi e appartenenza culinaria si distinguono candidati da revisione umana:non sono correzioni automatiche. catalogo-per-piatto.json include TUTTI i piatti con ingredienti,passi IT/EN,minuti e segnalazioni per il controllo integrale.I test semantici non dimostrano che gli altri titoli siano privi di problemi.

| Classe | Segnalazioni | Piatti distinti |
| --- | --- | --- |
| passi_numero | 757 | 431 |
| passi_generici | 485 | 304 |
| passi_diversi | 131 | 131 |
| ingrediente_titolo | 1 | 1 |
| tempo_implausibile | 0 | 0 |
| campi_mancanti | 2 | 2 |
| perimetro_culinario | 7 | 7 |
| piatti_base | 6 | 6 |
| sale_non_ingrediente | 114 | 114 |

## passi_numero

| dish_id | Piatto | Slot | Motivo | Certezza |
| --- | --- | --- | --- | --- |
| 032c3a28-343c-40d6-b89b-a96eb0ba45b3 | Orata e zucchine in padella | secondo | steps: 2;richiesti5–8 | certo |
| 04cf1610-3f4d-4dae-8ab1-aefffb9a8486 | Tacchino alla pizzaiola | secondo | steps: 2;richiesti5–8 | certo |
| 066def34-6d5d-473c-a4a7-b5c65c6b1d4f | Sarde in padella con finocchietto | secondo | steps: 3;richiesti5–8 | certo |
| 072c19c7-f72b-4d60-ac47-3378c2ff9ed8 | Pollo e funghi in padella | secondo | steps: 3;richiesti5–8 | certo |
| 09624782-535f-445a-836c-a34338a2b427 | Pasta integrale | contorno | steps: 3;richiesti5–8 | certo |
| 0a141969-42b0-4997-9d3d-ed96e0f9252d | Tacchino e melanzane in padella | secondo | steps: 3;richiesti5–8 | certo |
| 0bfe0d19-e5c6-4eef-8bfe-7fbea4f9d7d4 | Orata al forno con finocchi | secondo | steps: 2;richiesti5–8 | certo |
| 0e1b7e2e-769e-4dbb-aded-fee28989712f | Polenta | contorno | steps: 1;richiesti5–8 | certo |
| 0e1b7e2e-769e-4dbb-aded-fee28989712f | Polenta | contorno | steps_en: 1;richiesti5–8 | certo |
| 0ef5df81-a692-4f0c-b2b2-b4976236c57f | Sardine e finocchi in padella | secondo | steps: 3;richiesti5–8 | certo |
| 1376803e-3490-44de-a3be-6b05360ff0ce | Merluzzo e finocchi in padella | secondo | steps: 3;richiesti5–8 | certo |
| 15aaf1a1-f640-49d1-8978-a3c4879d55fb | Pollo e zucchine alla griglia | secondo | steps: 2;richiesti5–8 | certo |
| 1701f535-9e7e-4263-820e-c9c63f547f7c | Farinata di ceci | secondo | steps: 2;richiesti5–8 | certo |
| 1701f535-9e7e-4263-820e-c9c63f547f7c | Farinata di ceci | secondo | steps_en: 2;richiesti5–8 | certo |
| 1927a7c6-1b30-4d74-bde0-cd29d2800d50 | Sgombro in agrodolce | secondo | steps: 2;richiesti5–8 | certo |
| 19b48973-4dac-4d7a-afd4-093ceb98cb1c | Melanzane al forno con mozzarella | secondo | steps: 2;richiesti5–8 | certo |
| 1c286654-4cf5-4781-b115-bb12687bf91a | Insalata di rucola e pomodorini | contorno | steps: 2;richiesti5–8 | certo |
| 1c286654-4cf5-4781-b115-bb12687bf91a | Insalata di rucola e pomodorini | contorno | steps_en: 4;richiesti5–8 | certo |
| 1c6cc988-b2a1-44f3-8786-de630e7e34cc | Crema di riso con frutta | colazione | steps: 3;richiesti5–8 | certo |
| 1c6cc988-b2a1-44f3-8786-de630e7e34cc | Crema di riso con frutta | colazione | steps_en: 3;richiesti5–8 | certo |
| 1c7fce71-8b53-4e58-83aa-3ac4d12e7317 | Lenticchie in umido veloci | secondo | steps: 3;richiesti5–8 | certo |
| 1ea88888-90e2-4b78-9e89-6c7982e21a4e | Pane di segale | contorno | steps: 1;richiesti5–8 | certo |
| 1ea88888-90e2-4b78-9e89-6c7982e21a4e | Pane di segale | contorno | steps_en: 1;richiesti5–8 | certo |
| 22222222-0001-0001-0001-000000000001 | Riso con verdure | primo | steps: 4;richiesti5–8 | certo |
| 22222222-0001-0001-0001-000000000001 | Riso con verdure | primo | steps_en: 4;richiesti5–8 | certo |
| 223fd071-939b-407c-b153-cfa246edd72b | Pollo e pomodori in padella | secondo | steps: 2;richiesti5–8 | certo |
| 24da2bba-e00c-45ea-82f1-b9ab5d621a19 | Lenticchie in umido con verdure | secondo | steps: 4;richiesti5–8 | certo |
| 24da2bba-e00c-45ea-82f1-b9ab5d621a19 | Lenticchie in umido con verdure | secondo | steps_en: 4;richiesti5–8 | certo |
| 25cf34b5-2e46-443f-86ca-0fe618f9e463 | Cicoria ripassata | contorno | steps: 2;richiesti5–8 | certo |
| 25cf34b5-2e46-443f-86ca-0fe618f9e463 | Cicoria ripassata | contorno | steps_en: 4;richiesti5–8 | certo |
| 25e5dcfa-90a5-4c1c-9d6d-e363fd60d659 | Torta pasqualina | secondo | steps: 4;richiesti5–8 | certo |
| 25e5dcfa-90a5-4c1c-9d6d-e363fd60d659 | Torta pasqualina | secondo | steps_en: 4;richiesti5–8 | certo |
| 2738af3f-62ed-46fa-930f-885b985d2a0c | Uova in purgatorio | secondo | steps: 4;richiesti5–8 | certo |
| 290dd7e9-353e-4a51-b9de-03d03c9cb299 | Carote al limone e prezzemolo | contorno | steps: 2;richiesti5–8 | certo |
| 2945e33c-a52f-42e4-b11a-846aa53a46c3 | Insalata di uova e verdure | secondo | steps: 3;richiesti5–8 | certo |
| 2aaba05e-e850-41f3-a9ab-c1c2fb959ad4 | Spinaci al limone | contorno | steps: 2;richiesti5–8 | certo |
| 2aaba05e-e850-41f3-a9ab-c1c2fb959ad4 | Spinaci al limone | contorno | steps_en: 4;richiesti5–8 | certo |
| 2b32550a-6d31-497f-a92c-89138f66f491 | Fagioli e cavolo riccio in padella | secondo | steps: 2;richiesti5–8 | certo |
| 2bff380e-430e-4315-b04e-39cef7d60997 | Insalata di tonno e fagioli | secondo | steps: 3;richiesti5–8 | certo |
| 2d0adf98-0670-486e-985d-ddc3b11bc6b9 | Farro perlato | contorno | steps: 3;richiesti5–8 | certo |
| 2d0adf98-0670-486e-985d-ddc3b11bc6b9 | Farro perlato | contorno | steps_en: 3;richiesti5–8 | certo |
| 2f64e569-94d4-42b6-bdfc-731bd6c9dae6 | Branzino all'acqua pazza | secondo | steps: 2;richiesti5–8 | certo |
| 310c3710-c4ed-44eb-930d-e9de7413d218 | Pane integrale | contorno | steps: 1;richiesti5–8 | certo |
| 310c3710-c4ed-44eb-930d-e9de7413d218 | Pane integrale | contorno | steps_en: 1;richiesti5–8 | certo |
| 321c9301-ed8a-4417-81c3-1aa7a3bc3601 | Frittata di cavolfiore | secondo | steps: 4;richiesti5–8 | certo |
| 321c9301-ed8a-4417-81c3-1aa7a3bc3601 | Frittata di cavolfiore | secondo | steps_en: 4;richiesti5–8 | certo |
| 32835875-5e29-4af0-a225-955bbb142e0c | Carciofi in padella | contorno | steps: 2;richiesti5–8 | certo |
| 3287d056-ea11-46ab-9070-ca393673de95 | Arancia | colazione | steps: 1;richiesti5–8 | certo |
| 3287d056-ea11-46ab-9070-ca393673de95 | Arancia | colazione | steps_en: 1;richiesti5–8 | certo |
| 33713408-da18-409f-a88a-af40a256efba | Melanzane a funghetto | contorno | steps: 2;richiesti5–8 | certo |
| 33a16ffd-8333-4672-90e4-75718b384269 | Merluzzo con cavolo riccio | secondo | steps: 3;richiesti5–8 | certo |
| 33fd4b58-0cb4-4695-a423-657371896880 | Orata al forno con pomodorini | secondo | steps: 3;richiesti5–8 | certo |
| 37fa37d2-1706-42bf-b2a4-c071e6e777aa | Patate lesse | contorno | steps: 2;richiesti5–8 | certo |
| 37fa37d2-1706-42bf-b2a4-c071e6e777aa | Patate lesse | contorno | steps_en: 2;richiesti5–8 | certo |
| 3831a467-9568-4f68-9a3d-0dd610a80ab3 | Pane integrale | contorno | steps: 3;richiesti5–8 | certo |
| 3831a467-9568-4f68-9a3d-0dd610a80ab3 | Pane integrale | contorno | steps_en: 3;richiesti5–8 | certo |
| 3b9de306-bf43-4412-8c2a-99252ad9125f | Cipolle al forno | contorno | steps: 2;richiesti5–8 | certo |
| 3c249556-1ef7-46b7-9222-e6b217a8073a | Banana | colazione | steps: 1;richiesti5–8 | certo |
| 3c249556-1ef7-46b7-9222-e6b217a8073a | Banana | colazione | steps_en: 1;richiesti5–8 | certo |
| 3cd21c4e-760a-423d-b81d-1fd9704bbec5 | Sardine e pomodori in padella | secondo | steps: 3;richiesti5–8 | certo |
| 3ed55924-781c-4a5d-bf44-8fd77b7555e0 | Yogurt di soia | colazione | steps: 1;richiesti5–8 | certo |
| 3ed55924-781c-4a5d-bf44-8fd77b7555e0 | Yogurt di soia | colazione | steps_en: 1;richiesti5–8 | certo |
| 40780324-d1f0-4803-ab46-b145d6fcaf7b | Parmigiana di melanzane | secondo | steps: 4;richiesti5–8 | certo |
| 40780324-d1f0-4803-ab46-b145d6fcaf7b | Parmigiana di melanzane | secondo | steps_en: 4;richiesti5–8 | certo |
| 40cc7014-35fb-4703-8e72-dd0a67d7488e | Pane | contorno | steps: 1;richiesti5–8 | certo |
| 40cc7014-35fb-4703-8e72-dd0a67d7488e | Pane | contorno | steps_en: 1;richiesti5–8 | certo |
| 43cb8d0c-4fbd-4874-ac50-9e9b371a1f1f | Patate lesse | contorno | steps: 4;richiesti5–8 | certo |
| 44444444-0001-0001-0001-000000000001 | Uova con patate e verdura | primo | steps: 4;richiesti5–8 | certo |
| 44444444-0001-0001-0001-000000000001 | Uova con patate e verdura | primo | steps_en: 4;richiesti5–8 | certo |
| 44444444-0001-0002-0001-000000000002 | Salmone con due contorni | secondo | steps: 4;richiesti5–8 | certo |
| 44696d5f-4a56-4e1a-a5b3-f7fdd98dddd9 | Kiwi | colazione | steps: 1;richiesti5–8 | certo |
| 44696d5f-4a56-4e1a-a5b3-f7fdd98dddd9 | Kiwi | colazione | steps_en: 1;richiesti5–8 | certo |
| 45754750-9c4f-4d16-a590-460258cbb5a5 | Insalata di lenticchie con sedano e carote | secondo | steps: 4;richiesti5–8 | certo |
| 45754750-9c4f-4d16-a590-460258cbb5a5 | Insalata di lenticchie con sedano e carote | secondo | steps_en: 4;richiesti5–8 | certo |
| 46c211d5-aabf-4b97-a428-453441e8337c | Salmone e cavolo verza | secondo | steps: 2;richiesti5–8 | certo |
| 46fc23bb-330b-41aa-ac62-65ebca6f01a7 | Sgombro e rucola | secondo | steps: 2;richiesti5–8 | certo |
| 48c9f7e6-654b-45a7-bff2-3ee7d5bd9eaf | Vitello ai funghi | secondo | steps: 3;richiesti5–8 | certo |
| 49049b50-9e12-4f3f-96be-40144163943b | Salmone alla piastra con rucola | secondo | steps: 4;richiesti5–8 | certo |
| 4d4581d4-1903-453a-a460-941ba99f4b3b | Uova e peperoni in padella | secondo | steps: 3;richiesti5–8 | certo |
| 4d8e9437-84b1-4022-8b7e-9820ed3a95c9 | Verza stufata | contorno | steps: 2;richiesti5–8 | certo |
| 4de053b4-3d63-4c45-89e0-9cc193bb1b28 | Patate e fagiolini lessi | contorno | steps: 3;richiesti5–8 | certo |
| 4de053b4-3d63-4c45-89e0-9cc193bb1b28 | Patate e fagiolini lessi | contorno | steps_en: 3;richiesti5–8 | certo |
| 53299885-d661-410b-836f-615f4ab3891d | Branzino e zucchine in padella | secondo | steps: 3;richiesti5–8 | certo |
| 53a4eb0d-3695-48fd-97c9-c92f640f64c7 | Insalata tiepida di borlotti con cipolla rossa | secondo | steps: 4;richiesti5–8 | certo |
| 53a4eb0d-3695-48fd-97c9-c92f640f64c7 | Insalata tiepida di borlotti con cipolla rossa | secondo | steps_en: 4;richiesti5–8 | certo |
| 53ac22fe-96b3-4b5e-b628-20c67cb77d4d | Peperonata con uova | secondo | steps: 2;richiesti5–8 | certo |
| 53fa0f8f-8079-4ba0-b64a-9ba3aa3f18d9 | Petto di tacchino al timo | secondo | steps: 4;richiesti5–8 | certo |
| 53fafcd9-8d17-425c-95f8-e3c09a04cd8a | Uova e cavolo verza | secondo | steps: 2;richiesti5–8 | certo |
| 55555555-0001-0001-0001-000000000001 | Pasta con tonno e pomodoro | primo | steps: 4;richiesti5–8 | certo |
| 55555555-0001-0001-0001-000000000001 | Pasta con tonno e pomodoro | primo | steps_en: 4;richiesti5–8 | certo |
| 5838689e-bf1d-4cee-a001-ceabaf80d6f1 | Patate al forno al rosmarino | contorno | steps: 3;richiesti5–8 | certo |
| 5838689e-bf1d-4cee-a001-ceabaf80d6f1 | Patate al forno al rosmarino | contorno | steps_en: 3;richiesti5–8 | certo |
| 5a7b2d90-c4b0-4c1e-85e1-8676c9412e37 | Insalata di ceci e verdure | secondo | steps: 3;richiesti5–8 | certo |
| 5c26e1c4-ebd3-4777-841a-21c6d4dd66f2 | Couscous integrale | contorno | steps: 3;richiesti5–8 | certo |
| 5c26e1c4-ebd3-4777-841a-21c6d4dd66f2 | Couscous integrale | contorno | steps_en: 4;richiesti5–8 | certo |
| 5ec9b0d2-d57e-4ab7-8c95-6fd94bd0541f | Merluzzo e broccoli al forno | secondo | steps: 2;richiesti5–8 | certo |
| 5fc9770b-ffc8-4ce7-b162-afbac08ead7e | Fagiolini all'agro | contorno | steps: 2;richiesti5–8 | certo |
| 5fc9770b-ffc8-4ce7-b162-afbac08ead7e | Fagiolini all'agro | contorno | steps_en: 4;richiesti5–8 | certo |
| 64be79c2-797d-45be-b728-cc9896e46c73 | Pane carasau | contorno | steps: 1;richiesti5–8 | certo |
| 64be79c2-797d-45be-b728-cc9896e46c73 | Pane carasau | contorno | steps_en: 1;richiesti5–8 | certo |
| 652bc760-3ee0-4fef-9a3d-68f554861ca3 | Zucca al forno con rosmarino | contorno | steps: 2;richiesti5–8 | certo |
| 6532246c-6d12-45d7-921c-60be6975a4a8 | Coniglio alle erbe | secondo | steps: 2;richiesti5–8 | certo |
| 65e3b8ed-d956-4944-bdc7-f5d98051d2a2 | Riso integrale | contorno | steps: 3;richiesti5–8 | certo |
| 66666666-0001-0001-0001-000000000001 | Riso con carote e cipolla | primo | steps: 4;richiesti5–8 | certo |
| 66666666-0001-0001-0001-000000000001 | Riso con carote e cipolla | primo | steps_en: 4;richiesti5–8 | certo |
| 6897442b-0df6-439a-93d2-fffcc45850ce | Patate in tegame al pomodoro | contorno | steps: 3;richiesti5–8 | certo |
| 6897442b-0df6-439a-93d2-fffcc45850ce | Patate in tegame al pomodoro | contorno | steps_en: 3;richiesti5–8 | certo |
| 69f80bbd-ae77-4348-822c-310bd9285ca9 | Gamberi aglio e prezzemolo | secondo | steps: 4;richiesti5–8 | certo |
| 6da03221-009a-4e78-a520-127849513f7e | Melanzane ripiene al forno | secondo | steps: 4;richiesti5–8 | certo |
| 6da03221-009a-4e78-a520-127849513f7e | Melanzane ripiene al forno | secondo | steps_en: 4;richiesti5–8 | certo |
| 6e54ba5c-88d9-49a5-b84a-a7b06f2bac09 | Polpette di lenticchie al forno con farina di ceci | secondo | steps: 4;richiesti5–8 | certo |
| 6e54ba5c-88d9-49a5-b84a-a7b06f2bac09 | Polpette di lenticchie al forno con farina di ceci | secondo | steps_en: 4;richiesti5–8 | certo |
| 6f18108c-9cc6-4c35-b144-6c71fe64f0b6 | Frittata di patate | secondo | steps: 4;richiesti5–8 | certo |
| 6f18108c-9cc6-4c35-b144-6c71fe64f0b6 | Frittata di patate | secondo | steps_en: 4;richiesti5–8 | certo |
| 717cdd9a-654b-4e7f-a7bc-74215dd84f3f | Finocchi gratinati al forno | contorno | steps: 4;richiesti5–8 | certo |
| 717cdd9a-654b-4e7f-a7bc-74215dd84f3f | Finocchi gratinati al forno | contorno | steps_en: 4;richiesti5–8 | certo |
| 73c7002a-06e5-4b00-851c-896758095572 | Vitello al limone | secondo | steps: 3;richiesti5–8 | certo |
| 74cc6128-5d99-425e-9bc6-2c919686ffac | Pollo e peperoni in padella | secondo | steps: 2;richiesti5–8 | certo |
| 756dfc24-796e-43d0-afe2-f6258bae08c1 | Zucca in umido con pomodoro e salvia | contorno | steps: 4;richiesti5–8 | certo |
| 756dfc24-796e-43d0-afe2-f6258bae08c1 | Zucca in umido con pomodoro e salvia | contorno | steps_en: 4;richiesti5–8 | certo |
| 77777777-0001-0002-0001-000000000002 | Salmone con cavolfiore | secondo | steps: 4;richiesti5–8 | certo |
| 79e3717f-7c58-4b0b-ab72-9da12a5b3e9a | Pollo alla cacciatora | secondo | steps: 3;richiesti5–8 | certo |
| 7a7fdbe0-9e8e-4d6d-88de-e27a69d5b686 | Ceci e spinaci in padella | secondo | steps: 3;richiesti5–8 | certo |
| 7accdf5b-94f6-4a02-aa00-479e294d0704 | Seppie in umido | secondo | steps: 2;richiesti5–8 | certo |
| 7b13a60b-59b2-49ba-8abe-dd5c6444b399 | Tonno e fagioli con rucola | secondo | steps: 3;richiesti5–8 | certo |
| 7c2eee64-043b-459d-bdaa-85f6e4da55e5 | Tacchino e verza in padella | secondo | steps: 2;richiesti5–8 | certo |
| 7ec6212f-a46a-4361-a375-4cf5fab03e67 | Ceci arrostiti al timo con zucca e balsamico | secondo | steps: 3;richiesti5–8 | certo |
| 80a59d9d-562c-4d32-b939-4432b02393ea | Yogurt di soia con frutta e semi | colazione | steps: 2;richiesti5–8 | certo |
| 80a59d9d-562c-4d32-b939-4432b02393ea | Yogurt di soia con frutta e semi | colazione | steps_en: 2;richiesti5–8 | certo |
| 81690e67-d20a-43c4-8ce9-8f6c35c59c66 | Involtini di verza ripieni di riso e fagioli | secondo | steps: 4;richiesti5–8 | certo |
| 81690e67-d20a-43c4-8ce9-8f6c35c59c66 | Involtini di verza ripieni di riso e fagioli | secondo | steps_en: 4;richiesti5–8 | certo |
| 82196ad1-441e-451d-9326-e2603423016f | Tacchino e carciofi in padella | secondo | steps: 3;richiesti5–8 | certo |
| 83f81c90-18d0-4f32-970f-d754fd7aad08 | Zucca e ceci in umido | secondo | steps: 4;richiesti5–8 | certo |
| 83f81c90-18d0-4f32-970f-d754fd7aad08 | Zucca e ceci in umido | secondo | steps_en: 4;richiesti5–8 | certo |
| 85e5ecfa-f2c7-4f03-9ada-8bc932e5b0fa | Lupini con finocchi, arancia e aceto | secondo | steps: 3;richiesti5–8 | certo |
| 874c343d-ca14-4d9e-bdd9-c95f002c7666 | Merluzzo al cartoccio con pomodorini e olive | secondo | steps: 3;richiesti5–8 | certo |
| 874c343d-ca14-4d9e-bdd9-c95f002c7666 | Merluzzo al cartoccio con pomodorini e olive | secondo | steps_en: 3;richiesti5–8 | certo |
| 878be54a-1e56-4a00-bc43-cc1691ae550c | Pane senza glutine tostato con marmellata | colazione | steps: 2;richiesti5–8 | certo |
| 878be54a-1e56-4a00-bc43-cc1691ae550c | Pane senza glutine tostato con marmellata | colazione | steps_en: 2;richiesti5–8 | certo |
| 8aff5843-2bf3-4f78-acc3-49d05945d35d | Spinaci e uova in padella | secondo | steps: 3;richiesti5–8 | certo |
| 8b168db5-ea79-4fda-83b6-806d773462c5 | Patate al forno | contorno | steps: 2;richiesti5–8 | certo |
| 8b168db5-ea79-4fda-83b6-806d773462c5 | Patate al forno | contorno | steps_en: 2;richiesti5–8 | certo |
| 8bb74269-17fc-4e3a-9676-0944eefdfdf3 | Sgombro e patate al forno | secondo | steps: 3;richiesti5–8 | certo |
| 8d57b79e-34d4-40e6-80a3-581f86bc4dac | Pollo alle erbe con broccoli | secondo | steps: 3;richiesti5–8 | certo |
| 950107bb-00a2-4b6b-9983-b01e4f8c779e | Pane senza glutine | contorno | steps: 1;richiesti5–8 | certo |
| 950107bb-00a2-4b6b-9983-b01e4f8c779e | Pane senza glutine | contorno | steps_en: 1;richiesti5–8 | certo |
| 95167b59-8550-4b85-95b9-0b3d34a437ea | Pollo alla griglia con rosmarino | secondo | steps: 4;richiesti5–8 | certo |
| 9560b1b7-e1d6-40f2-9331-788dee9b6208 | Gallette di riso | contorno | steps: 1;richiesti5–8 | certo |
| 9560b1b7-e1d6-40f2-9331-788dee9b6208 | Gallette di riso | contorno | steps_en: 1;richiesti5–8 | certo |
| 96bbdb2f-9380-41ca-b8a3-252208449af7 | Maiale al finocchio in padella | secondo | steps: 2;richiesti5–8 | certo |
| 96de5354-7b07-4f5c-8f1e-2f9a2231cc14 | Fiocchi d'avena | colazione | steps: 1;richiesti5–8 | certo |
| 96de5354-7b07-4f5c-8f1e-2f9a2231cc14 | Fiocchi d'avena | colazione | steps_en: 1;richiesti5–8 | certo |
| 9c2d00ff-af93-414c-9cc5-47e5715db659 | Gamberi e pomodorini in padella | secondo | steps: 2;richiesti5–8 | certo |
| 9fd0677e-228e-4b27-a33a-f96c4247cae6 | Patate in padella | contorno | steps: 2;richiesti5–8 | certo |
| 9fd0677e-228e-4b27-a33a-f96c4247cae6 | Patate in padella | contorno | steps_en: 2;richiesti5–8 | certo |
| 9ffec7b2-e67d-4434-91d5-83b7b8506431 | Orata e verdure al forno | secondo | steps: 3;richiesti5–8 | certo |
| a070a043-a86b-4f04-a723-19f3e89cf47b | Merluzzo in padella al limone | secondo | steps: 4;richiesti5–8 | certo |
| a1900001-0000-0000-0000-000000000002 | Orzo con funghi e piselli | primo | steps: 3;richiesti5–8 | certo |
| a1900001-0000-0000-0000-000000000002 | Orzo con funghi e piselli | primo | steps_en: 3;richiesti5–8 | certo |
| a1900001-0000-0000-0000-000000000005 | Farro con radicchio e noci | primo | steps: 3;richiesti5–8 | certo |
| a1900001-0000-0000-0000-000000000005 | Farro con radicchio e noci | primo | steps_en: 3;richiesti5–8 | certo |
| a1900001-0000-0000-0000-000000000007 | Riso con finocchi e arancia | primo | steps: 3;richiesti5–8 | certo |
| a1900001-0000-0000-0000-000000000007 | Riso con finocchi e arancia | primo | steps_en: 3;richiesti5–8 | certo |
| a1900001-0000-0000-0000-000000000008 | Orzo con pomodorini e rucola | primo | steps: 2;richiesti5–8 | certo |
| a1900001-0000-0000-0000-000000000008 | Orzo con pomodorini e rucola | primo | steps_en: 2;richiesti5–8 | certo |
| a1900001-0000-0000-0000-000000000009 | Pasta con polpo e pomodoro | primo | steps: 3;richiesti5–8 | certo |
| a1900001-0000-0000-0000-000000000009 | Pasta con polpo e pomodoro | primo | steps_en: 3;richiesti5–8 | certo |
| a1900001-0000-0000-0000-000000000011 | Riso con cavoletti | primo | steps: 3;richiesti5–8 | certo |
| a1900001-0000-0000-0000-000000000011 | Riso con cavoletti | primo | steps_en: 3;richiesti5–8 | certo |
| a1900001-0000-0000-0000-000000000012 | Pasta con porri e pecorino | primo | steps: 2;richiesti5–8 | certo |
| a1900001-0000-0000-0000-000000000012 | Pasta con porri e pecorino | primo | steps_en: 2;richiesti5–8 | certo |
| a1900001-0000-0000-0000-000000000013 | Farro con sedano e carote | primo | steps: 3;richiesti5–8 | certo |
| a1900001-0000-0000-0000-000000000013 | Farro con sedano e carote | primo | steps_en: 3;richiesti5–8 | certo |
| a25f97bf-7c9c-4d07-8330-ef0226cac052 | Sformato di zucca | secondo | steps: 4;richiesti5–8 | certo |
| a25f97bf-7c9c-4d07-8330-ef0226cac052 | Sformato di zucca | secondo | steps_en: 4;richiesti5–8 | certo |
| a27106fb-e60f-44c7-86f8-faa8ac121ce4 | Gallette di riso al sesamo | contorno | steps: 1;richiesti5–8 | certo |
| a27106fb-e60f-44c7-86f8-faa8ac121ce4 | Gallette di riso al sesamo | contorno | steps_en: 1;richiesti5–8 | certo |
| a2900001-0000-0000-0000-000000000003 | Seppie con piselli | secondo | steps: 2;richiesti5–8 | certo |
| a2900001-0000-0000-0000-000000000004 | Polpo con patate | secondo | steps: 2;richiesti5–8 | certo |
| a2900001-0000-0000-0000-000000000011 | Tacchino con porri | secondo | steps: 2;richiesti5–8 | certo |
| a2900001-0000-0000-0000-000000000012 | Pecorino con fave | secondo | steps: 3;richiesti5–8 | certo |
| a2900001-0000-0000-0000-000000000012 | Pecorino con fave | secondo | steps_en: 3;richiesti5–8 | certo |
| a2900001-0000-0000-0000-000000000013 | Trota con finocchi | secondo | steps: 2;richiesti5–8 | certo |
| a2900001-0000-0000-0000-000000000014 | Manzo con cavoletti | secondo | steps: 2;richiesti5–8 | certo |
| a2977fa2-197b-49e1-a2db-47544245a32d | Scaloppine al limone | secondo | steps: 3;richiesti5–8 | certo |
| a3900001-0000-0000-0000-000000000001 | Cavoletti saltati | contorno | steps: 1;richiesti5–8 | certo |
| a3900001-0000-0000-0000-000000000001 | Cavoletti saltati | contorno | steps_en: 1;richiesti5–8 | certo |
| a3900001-0000-0000-0000-000000000002 | Porri stufati | contorno | steps: 1;richiesti5–8 | certo |
| a3900001-0000-0000-0000-000000000002 | Porri stufati | contorno | steps_en: 1;richiesti5–8 | certo |
| a3900001-0000-0000-0000-000000000003 | Sedano e carote | contorno | steps: 1;richiesti5–8 | certo |
| a3900001-0000-0000-0000-000000000003 | Sedano e carote | contorno | steps_en: 1;richiesti5–8 | certo |
| a3900001-0000-0000-0000-000000000004 | Finocchi al forno | contorno | steps: 1;richiesti5–8 | certo |
| a3900001-0000-0000-0000-000000000004 | Finocchi al forno | contorno | steps_en: 1;richiesti5–8 | certo |
| a3900001-0000-0000-0000-000000000005 | Rucola e pomodorini | contorno | steps: 1;richiesti5–8 | certo |
| a3900001-0000-0000-0000-000000000005 | Rucola e pomodorini | contorno | steps_en: 1;richiesti5–8 | certo |
| a3900001-0000-0000-0000-000000000006 | Radicchio grigliato | contorno | steps: 1;richiesti5–8 | certo |
| a3900001-0000-0000-0000-000000000006 | Radicchio grigliato | contorno | steps_en: 1;richiesti5–8 | certo |
| a3900001-0000-0000-0000-000000000007 | Cetrioli in insalata | contorno | steps: 1;richiesti5–8 | certo |
| a3900001-0000-0000-0000-000000000007 | Cetrioli in insalata | contorno | steps_en: 1;richiesti5–8 | certo |
| a3900001-0000-0000-0000-000000000008 | Insalata di finocchi e arance | contorno | steps: 1;richiesti5–8 | certo |
| a3900001-0000-0000-0000-000000000008 | Insalata di finocchi e arance | contorno | steps_en: 1;richiesti5–8 | certo |
| a3900001-0000-0000-0000-000000000009 | Zucchine e menta | contorno | steps: 1;richiesti5–8 | certo |
| a3900001-0000-0000-0000-000000000009 | Zucchine e menta | contorno | steps_en: 1;richiesti5–8 | certo |
| a3900001-0000-0000-0000-000000000011 | Cavolo e mele | contorno | steps: 1;richiesti5–8 | certo |
| a3900001-0000-0000-0000-000000000011 | Cavolo e mele | contorno | steps_en: 1;richiesti5–8 | certo |
| a3900001-0000-0000-0000-000000000012 | Peperoni e cipolle | contorno | steps: 1;richiesti5–8 | certo |
| a3900001-0000-0000-0000-000000000012 | Peperoni e cipolle | contorno | steps_en: 1;richiesti5–8 | certo |
| a3900001-0000-0000-0000-000000000013 | Broccoli e mandorle | contorno | steps: 1;richiesti5–8 | certo |
| a3900001-0000-0000-0000-000000000013 | Broccoli e mandorle | contorno | steps_en: 1;richiesti5–8 | certo |
| a3ff8f9c-c434-410b-83aa-e41490f5acfa | Branzino e finocchi al forno | secondo | steps: 2;richiesti5–8 | certo |
| a4900001-0000-0000-0000-000000000001 | Yogurt con fragole | colazione | steps: 1;richiesti5–8 | certo |
| a4900001-0000-0000-0000-000000000001 | Yogurt con fragole | colazione | steps_en: 1;richiesti5–8 | certo |
| a4900001-0000-0000-0000-000000000003 | Cornflakes con uva | colazione | steps: 1;richiesti5–8 | certo |
| a4900001-0000-0000-0000-000000000003 | Cornflakes con uva | colazione | steps_en: 1;richiesti5–8 | certo |
| a4900001-0000-0000-0000-000000000007 | Caffè con pane e marmellata | colazione | steps: 1;richiesti5–8 | certo |
| a4900001-0000-0000-0000-000000000007 | Caffè con pane e marmellata | colazione | steps_en: 1;richiesti5–8 | certo |
| a4900001-0000-0000-0000-000000000008 | Yogurt con ciliegie | colazione | steps: 1;richiesti5–8 | certo |
| a4900001-0000-0000-0000-000000000008 | Yogurt con ciliegie | colazione | steps_en: 1;richiesti5–8 | certo |
| a4900001-0000-0000-0000-000000000012 | Yogurt con cachi | colazione | steps: 1;richiesti5–8 | certo |
| a4900001-0000-0000-0000-000000000012 | Yogurt con cachi | colazione | steps_en: 1;richiesti5–8 | certo |
| a5900001-0000-0000-0000-000000000001 | Fragole e yogurt | spuntino | steps: 1;richiesti5–8 | certo |
| a5900001-0000-0000-0000-000000000001 | Fragole e yogurt | spuntino | steps_en: 1;richiesti5–8 | certo |
| a5900001-0000-0000-0000-000000000002 | Uva e mandorle | spuntino | steps: 1;richiesti5–8 | certo |
| a5900001-0000-0000-0000-000000000002 | Uva e mandorle | spuntino | steps_en: 1;richiesti5–8 | certo |
| a5900001-0000-0000-0000-000000000003 | Ananas fresco | spuntino | steps: 1;richiesti5–8 | certo |
| a5900001-0000-0000-0000-000000000003 | Ananas fresco | spuntino | steps_en: 1;richiesti5–8 | certo |
| a5900001-0000-0000-0000-000000000005 | Ciliegie fresche | spuntino | steps: 1;richiesti5–8 | certo |
| a5900001-0000-0000-0000-000000000005 | Ciliegie fresche | spuntino | steps_en: 1;richiesti5–8 | certo |
| a5900001-0000-0000-0000-000000000006 | Cachi e noci | spuntino | steps: 1;richiesti5–8 | certo |
| a5900001-0000-0000-0000-000000000006 | Cachi e noci | spuntino | steps_en: 1;richiesti5–8 | certo |
| a5900001-0000-0000-0000-000000000007 | Yogurt con cioccolato e fragole | spuntino | steps: 1;richiesti5–8 | certo |
| a5900001-0000-0000-0000-000000000007 | Yogurt con cioccolato e fragole | spuntino | steps_en: 1;richiesti5–8 | certo |
| a5900001-0000-0000-0000-000000000008 | Savoiardi con caffè | spuntino | steps: 1;richiesti5–8 | certo |
| a5900001-0000-0000-0000-000000000008 | Savoiardi con caffè | spuntino | steps_en: 1;richiesti5–8 | certo |
| a5900001-0000-0000-0000-000000000009 | Uva e cioccolato fondente | spuntino | steps: 1;richiesti5–8 | certo |
| a5900001-0000-0000-0000-000000000009 | Uva e cioccolato fondente | spuntino | steps_en: 1;richiesti5–8 | certo |
| a5900001-0000-0000-0000-000000000011 | Ananas con mandorle | spuntino | steps: 1;richiesti5–8 | certo |
| a5900001-0000-0000-0000-000000000011 | Ananas con mandorle | spuntino | steps_en: 1;richiesti5–8 | certo |
| a5900001-0000-0000-0000-000000000012 | Ciliegie e yogurt | spuntino | steps: 1;richiesti5–8 | certo |
| a5900001-0000-0000-0000-000000000012 | Ciliegie e yogurt | spuntino | steps_en: 1;richiesti5–8 | certo |
| a5900001-0000-0000-0000-000000000013 | Cachi e cioccolato fondente | spuntino | steps: 1;richiesti5–8 | certo |
| a5900001-0000-0000-0000-000000000013 | Cachi e cioccolato fondente | spuntino | steps_en: 1;richiesti5–8 | certo |
| a5c0c0a3-4a90-4d0a-93dc-59e60075b189 | Fette biscottate | colazione | steps: 1;richiesti5–8 | certo |
| a5c0c0a3-4a90-4d0a-93dc-59e60075b189 | Fette biscottate | colazione | steps_en: 1;richiesti5–8 | certo |
| a6900001-0000-0000-0000-000000000004 | Macedonia con uva e ananas | dolce | steps: 1;richiesti5–8 | certo |
| a6900001-0000-0000-0000-000000000004 | Macedonia con uva e ananas | dolce | steps_en: 1;richiesti5–8 | certo |
| a6900001-0000-0000-0000-000000000005 | Ciliegie al forno | dolce | steps: 1;richiesti5–8 | certo |
| a6900001-0000-0000-0000-000000000005 | Ciliegie al forno | dolce | steps_en: 1;richiesti5–8 | certo |
| a6900001-0000-0000-0000-000000000007 | Coppa gelato con frutta | dolce | steps: 1;richiesti5–8 | certo |
| a6900001-0000-0000-0000-000000000007 | Coppa gelato con frutta | dolce | steps_en: 1;richiesti5–8 | certo |
| a6900001-0000-0000-0000-000000000008 | Cachi con mascarpone | dolce | steps: 1;richiesti5–8 | certo |
| a6900001-0000-0000-0000-000000000008 | Cachi con mascarpone | dolce | steps_en: 1;richiesti5–8 | certo |
| a6900001-0000-0000-0000-000000000013 | Gelato alla fragola | dolce | steps: 1;richiesti5–8 | certo |
| a6900001-0000-0000-0000-000000000013 | Gelato alla fragola | dolce | steps_en: 1;richiesti5–8 | certo |
| a6b6b3b3-f7a1-49fe-9f46-7b90cda5eb9b | Hamburger di manzo in padella | secondo | steps: 4;richiesti5–8 | certo |
| a6b6b3b3-f7a1-49fe-9f46-7b90cda5eb9b | Hamburger di manzo in padella | secondo | steps_en: 4;richiesti5–8 | certo |
| a72417f4-86e3-45c9-871d-fdd5d9e22aa2 | Tonno fresco alla siciliana | secondo | steps: 2;richiesti5–8 | certo |
| a84fc16e-cfe9-42b7-9758-433bc86b8945 | Involtini di tacchino leggeri | secondo | steps: 2;richiesti5–8 | certo |
| a9488b47-aeb1-4985-a084-fb4eb8247c14 | Insalata di finocchi | contorno | steps: 2;richiesti5–8 | certo |
| a9488b47-aeb1-4985-a084-fb4eb8247c14 | Insalata di finocchi | contorno | steps_en: 4;richiesti5–8 | certo |
| ab40e566-ce8f-4332-a8c8-4a7014b79254 | Tonno fresco e pomodorini | secondo | steps: 2;richiesti5–8 | certo |
| ab81068c-9cb5-443b-b43e-cbc2a39d33d0 | Yogurt bianco | colazione | steps: 1;richiesti5–8 | certo |
| ab81068c-9cb5-443b-b43e-cbc2a39d33d0 | Yogurt bianco | colazione | steps_en: 1;richiesti5–8 | certo |
| ad2810df-f481-42e1-96d6-511df9c18416 | Verza e fagioli in umido | secondo | steps: 4;richiesti5–8 | certo |
| ad2810df-f481-42e1-96d6-511df9c18416 | Verza e fagioli in umido | secondo | steps_en: 4;richiesti5–8 | certo |
| ae6cec5d-7cab-4030-b956-cdd0bc49e8c4 | Patate schiacciate all'olio e prezzemolo | contorno | steps: 3;richiesti5–8 | certo |
| ae6cec5d-7cab-4030-b956-cdd0bc49e8c4 | Patate schiacciate all'olio e prezzemolo | contorno | steps_en: 3;richiesti5–8 | certo |
| b1a00001-0000-0000-0000-000000000001 | Miglio con verdure | primo | steps: 3;richiesti5–8 | certo |
| b1a00001-0000-0000-0000-000000000001 | Miglio con verdure | primo | steps_en: 3;richiesti5–8 | certo |
| b1a00001-0000-0000-0000-000000000002 | Grano saraceno con funghi | primo | steps: 3;richiesti5–8 | certo |
| b1a00001-0000-0000-0000-000000000002 | Grano saraceno con funghi | primo | steps_en: 3;richiesti5–8 | certo |
| b1a00001-0000-0000-0000-000000000003 | Couscous con verdure miste | primo | steps: 3;richiesti5–8 | certo |
| b1a00001-0000-0000-0000-000000000003 | Couscous con verdure miste | primo | steps_en: 3;richiesti5–8 | certo |
| b1a00001-0000-0000-0000-000000000004 | Pasta integrale con broccoli | primo | steps: 2;richiesti5–8 | certo |
| b1a00001-0000-0000-0000-000000000004 | Pasta integrale con broccoli | primo | steps_en: 2;richiesti5–8 | certo |
| b1a00001-0000-0000-0000-000000000006 | Riso basmati con verdure | primo | steps: 3;richiesti5–8 | certo |
| b1a00001-0000-0000-0000-000000000006 | Riso basmati con verdure | primo | steps_en: 3;richiesti5–8 | certo |
| b1a00001-0000-0000-0000-000000000007 | Farro perlato con pomodoro | primo | steps: 2;richiesti5–8 | certo |
| b1a00001-0000-0000-0000-000000000007 | Farro perlato con pomodoro | primo | steps_en: 2;richiesti5–8 | certo |
| b1a00001-0000-0000-0000-000000000008 | Pasta integrale con melanzane | primo | steps: 2;richiesti5–8 | certo |
| b1a00001-0000-0000-0000-000000000008 | Pasta integrale con melanzane | primo | steps_en: 2;richiesti5–8 | certo |
| b1a00001-0000-0000-0000-000000000009 | Couscous con ceci | primo | steps: 2;richiesti5–8 | certo |
| b1a00001-0000-0000-0000-000000000009 | Couscous con ceci | primo | steps_en: 2;richiesti5–8 | certo |
| b1a00001-0000-0000-0000-000000000010 | Grano saraceno con zucca | primo | steps: 3;richiesti5–8 | certo |
| b1a00001-0000-0000-0000-000000000010 | Grano saraceno con zucca | primo | steps_en: 3;richiesti5–8 | certo |
| b1a00001-0000-0000-0000-000000000012 | Miglio con cavolo verza | primo | steps: 3;richiesti5–8 | certo |
| b1a00001-0000-0000-0000-000000000012 | Miglio con cavolo verza | primo | steps_en: 3;richiesti5–8 | certo |
| b1a00001-0000-0000-0000-000000000015 | Farro con barbabietole | primo | steps: 2;richiesti5–8 | certo |
| b1a00001-0000-0000-0000-000000000015 | Farro con barbabietole | primo | steps_en: 2;richiesti5–8 | certo |
| b1a00001-0000-0000-0000-000000000016 | Orzo con rape | primo | steps: 2;richiesti5–8 | certo |
| b1a00001-0000-0000-0000-000000000016 | Orzo con rape | primo | steps_en: 2;richiesti5–8 | certo |
| b1a00001-0000-0000-0000-000000000017 | Couscous con verdure e mandorle | primo | steps: 2;richiesti5–8 | certo |
| b1a00001-0000-0000-0000-000000000017 | Couscous con verdure e mandorle | primo | steps_en: 2;richiesti5–8 | certo |
| b1a00001-0000-0000-0000-000000000018 | Grano saraceno con carciofi | primo | steps: 3;richiesti5–8 | certo |
| b1a00001-0000-0000-0000-000000000018 | Grano saraceno con carciofi | primo | steps_en: 3;richiesti5–8 | certo |
| b29d57e7-db25-4cdf-8329-e275de84c7eb | Ceci e patate in umido | secondo | steps: 4;richiesti5–8 | certo |
| b29d57e7-db25-4cdf-8329-e275de84c7eb | Ceci e patate in umido | secondo | steps_en: 4;richiesti5–8 | certo |
| b2a00001-0000-0000-0000-000000000001 | Branzino al forno con limone | secondo | steps: 2;richiesti5–8 | certo |
| b2a00001-0000-0000-0000-000000000001 | Branzino al forno con limone | secondo | steps_en: 9;richiesti5–8 | certo |
| b2a00001-0000-0000-0000-000000000002 | Orata alla griglia | secondo | steps: 1;richiesti5–8 | certo |
| b2a00001-0000-0000-0000-000000000002 | Orata alla griglia | secondo | steps_en: 10;richiesti5–8 | certo |
| b2a00001-0000-0000-0000-000000000004 | Acciughe marinate | secondo | steps: 1;richiesti5–8 | certo |
| b2a00001-0000-0000-0000-000000000004 | Acciughe marinate | secondo | steps_en: 9;richiesti5–8 | certo |
| b2a00001-0000-0000-0000-000000000006 | Lonza di maiale con verdure | secondo | steps: 2;richiesti5–8 | certo |
| b2a00001-0000-0000-0000-000000000006 | Lonza di maiale con verdure | secondo | steps_en: 9;richiesti5–8 | certo |
| b2a00001-0000-0000-0000-000000000007 | Vitello con funghi | secondo | steps: 2;richiesti5–8 | certo |
| b2a00001-0000-0000-0000-000000000007 | Vitello con funghi | secondo | steps_en: 9;richiesti5–8 | certo |
| b2a00001-0000-0000-0000-000000000008 | Pollo coscia al forno con patate | secondo | steps: 2;richiesti5–8 | certo |
| b2a00001-0000-0000-0000-000000000008 | Pollo coscia al forno con patate | secondo | steps_en: 9;richiesti5–8 | certo |
| b2a00001-0000-0000-0000-000000000014 | Branzino con carciofi | secondo | steps: 1;richiesti5–8 | certo |
| b2a00001-0000-0000-0000-000000000014 | Branzino con carciofi | secondo | steps_en: 9;richiesti5–8 | certo |
| b2a00001-0000-0000-0000-000000000015 | Sgombro con finocchi | secondo | steps: 1;richiesti5–8 | certo |
| b2a00001-0000-0000-0000-000000000015 | Sgombro con finocchi | secondo | steps_en: 9;richiesti5–8 | certo |
| b2a00001-0000-0000-0000-000000000016 | Pollo coscia con cavolo verza | secondo | steps: 2;richiesti5–8 | certo |
| b2a00001-0000-0000-0000-000000000016 | Pollo coscia con cavolo verza | secondo | steps_en: 9;richiesti5–8 | certo |
| b3a00001-0000-0000-0000-000000000001 | Cavolo verza saltato | contorno | steps: 1;richiesti5–8 | certo |
| b3a00001-0000-0000-0000-000000000001 | Cavolo verza saltato | contorno | steps_en: 1;richiesti5–8 | certo |
| b3a00001-0000-0000-0000-000000000002 | Barbabietole in insalata | contorno | steps: 1;richiesti5–8 | certo |
| b3a00001-0000-0000-0000-000000000002 | Barbabietole in insalata | contorno | steps_en: 1;richiesti5–8 | certo |
| b3a00001-0000-0000-0000-000000000003 | Rape saltate | contorno | steps: 1;richiesti5–8 | certo |
| b3a00001-0000-0000-0000-000000000003 | Rape saltate | contorno | steps_en: 1;richiesti5–8 | certo |
| b3a00001-0000-0000-0000-000000000004 | Scarola ripassata | contorno | steps: 1;richiesti5–8 | certo |
| b3a00001-0000-0000-0000-000000000004 | Scarola ripassata | contorno | steps_en: 1;richiesti5–8 | certo |
| b3a00001-0000-0000-0000-000000000005 | Bieta saltata | contorno | steps: 1;richiesti5–8 | certo |
| b3a00001-0000-0000-0000-000000000005 | Bieta saltata | contorno | steps_en: 1;richiesti5–8 | certo |
| b3a00001-0000-0000-0000-000000000006 | Zucca al forno con rosmarino | contorno | steps: 1;richiesti5–8 | certo |
| b3a00001-0000-0000-0000-000000000006 | Zucca al forno con rosmarino | contorno | steps_en: 1;richiesti5–8 | certo |
| b3a00001-0000-0000-0000-000000000007 | Insalata di barbabietole e rucola | contorno | steps: 1;richiesti5–8 | certo |
| b3a00001-0000-0000-0000-000000000007 | Insalata di barbabietole e rucola | contorno | steps_en: 1;richiesti5–8 | certo |
| b3a00001-0000-0000-0000-000000000008 | Verdure miste al vapore | contorno | steps: 1;richiesti5–8 | certo |
| b3a00001-0000-0000-0000-000000000008 | Verdure miste al vapore | contorno | steps_en: 1;richiesti5–8 | certo |
| b3a00001-0000-0000-0000-000000000009 | Insalata di scarola e finocchi | contorno | steps: 1;richiesti5–8 | certo |
| b3a00001-0000-0000-0000-000000000009 | Insalata di scarola e finocchi | contorno | steps_en: 1;richiesti5–8 | certo |
| b3a00001-0000-0000-0000-000000000010 | Bieta e patate | contorno | steps: 1;richiesti5–8 | certo |
| b3a00001-0000-0000-0000-000000000010 | Bieta e patate | contorno | steps_en: 1;richiesti5–8 | certo |
| b3a00001-0000-0000-0000-000000000011 | Cavolo verza e carote | contorno | steps: 1;richiesti5–8 | certo |
| b3a00001-0000-0000-0000-000000000011 | Cavolo verza e carote | contorno | steps_en: 1;richiesti5–8 | certo |
| b3a00001-0000-0000-0000-000000000012 | Rape e finocchi | contorno | steps: 1;richiesti5–8 | certo |
| b3a00001-0000-0000-0000-000000000012 | Rape e finocchi | contorno | steps_en: 1;richiesti5–8 | certo |
| b4a00001-0000-0000-0000-000000000002 | Pane con albicocche | colazione | steps: 1;richiesti5–8 | certo |
| b4a00001-0000-0000-0000-000000000002 | Pane con albicocche | colazione | steps_en: 1;richiesti5–8 | certo |
| b4a00001-0000-0000-0000-000000000004 | Cornflakes con pesche | colazione | steps: 1;richiesti5–8 | certo |
| b4a00001-0000-0000-0000-000000000004 | Cornflakes con pesche | colazione | steps_en: 1;richiesti5–8 | certo |
| b4a00001-0000-0000-0000-000000000005 | Pane con marmellata e albicocche | colazione | steps: 1;richiesti5–8 | certo |
| b4a00001-0000-0000-0000-000000000005 | Pane con marmellata e albicocche | colazione | steps_en: 1;richiesti5–8 | certo |
| b4a00001-0000-0000-0000-000000000006 | Fette biscottate con prugne | colazione | steps: 1;richiesti5–8 | certo |
| b4a00001-0000-0000-0000-000000000006 | Fette biscottate con prugne | colazione | steps_en: 1;richiesti5–8 | certo |
| b4a00001-0000-0000-0000-000000000007 | Yogurt con cereali e pesche | colazione | steps: 1;richiesti5–8 | certo |
| b4a00001-0000-0000-0000-000000000007 | Yogurt con cereali e pesche | colazione | steps_en: 1;richiesti5–8 | certo |
| b4a00001-0000-0000-0000-000000000009 | Latte con savoiardi e albicocche | colazione | steps: 1;richiesti5–8 | certo |
| b4a00001-0000-0000-0000-000000000009 | Latte con savoiardi e albicocche | colazione | steps_en: 1;richiesti5–8 | certo |
| b4a00001-0000-0000-0000-000000000012 | Pane tostato con prugne e mandorle | colazione | steps: 1;richiesti5–8 | certo |
| b4a00001-0000-0000-0000-000000000012 | Pane tostato con prugne e mandorle | colazione | steps_en: 1;richiesti5–8 | certo |
| b5a00001-0000-0000-0000-000000000001 | Pesche fresche | spuntino | steps: 1;richiesti5–8 | certo |
| b5a00001-0000-0000-0000-000000000001 | Pesche fresche | spuntino | steps_en: 1;richiesti5–8 | certo |
| b5a00001-0000-0000-0000-000000000002 | Albicocche e mandorle | spuntino | steps: 1;richiesti5–8 | certo |
| b5a00001-0000-0000-0000-000000000002 | Albicocche e mandorle | spuntino | steps_en: 1;richiesti5–8 | certo |
| b5a00001-0000-0000-0000-000000000003 | Prugne fresche | spuntino | steps: 1;richiesti5–8 | certo |
| b5a00001-0000-0000-0000-000000000003 | Prugne fresche | spuntino | steps_en: 1;richiesti5–8 | certo |
| b5a00001-0000-0000-0000-000000000004 | Yogurt con pesche e miele | spuntino | steps: 1;richiesti5–8 | certo |
| b5a00001-0000-0000-0000-000000000004 | Yogurt con pesche e miele | spuntino | steps_en: 1;richiesti5–8 | certo |
| b5a00001-0000-0000-0000-000000000007 | Albicocche e cioccolato fondente | spuntino | steps: 1;richiesti5–8 | certo |
| b5a00001-0000-0000-0000-000000000007 | Albicocche e cioccolato fondente | spuntino | steps_en: 1;richiesti5–8 | certo |
| b5a00001-0000-0000-0000-000000000008 | Prugne e noci | spuntino | steps: 1;richiesti5–8 | certo |
| b5a00001-0000-0000-0000-000000000008 | Prugne e noci | spuntino | steps_en: 1;richiesti5–8 | certo |
| b5a00001-0000-0000-0000-000000000010 | Yogurt con prugne e mandorle | spuntino | steps: 1;richiesti5–8 | certo |
| b5a00001-0000-0000-0000-000000000010 | Yogurt con prugne e mandorle | spuntino | steps_en: 1;richiesti5–8 | certo |
| b5a00001-0000-0000-0000-000000000011 | Pesche e cioccolato fondente | spuntino | steps: 1;richiesti5–8 | certo |
| b5a00001-0000-0000-0000-000000000011 | Pesche e cioccolato fondente | spuntino | steps_en: 1;richiesti5–8 | certo |
| b5a00001-0000-0000-0000-000000000012 | Frutta secca mista (mandorle e noci) | spuntino | steps: 1;richiesti5–8 | certo |
| b5a00001-0000-0000-0000-000000000012 | Frutta secca mista (mandorle e noci) | spuntino | steps_en: 1;richiesti5–8 | certo |
| b5ba0c0b-9fd0-4405-8fbe-2891ae05cc17 | Cavolo nero saltato | contorno | steps: 2;richiesti5–8 | certo |
| b6d7fce8-3d7b-4c07-b88a-bb6bf3eaa8a3 | Pollo e broccoli al forno | secondo | steps: 2;richiesti5–8 | certo |
| b7e7d64c-3767-4ea1-8435-db3a760d2e14 | Salmone e finocchi in padella | secondo | steps: 3;richiesti5–8 | certo |
| b80d2db0-0ddd-48d4-8fa5-a702efeee666 | Frittata di cipolle | secondo | steps: 2;richiesti5–8 | certo |
| b94fa855-31e7-4fc2-b2eb-36565484417b | Radicchio alla griglia | contorno | steps: 2;richiesti5–8 | certo |
| b959174c-7d47-4492-bb93-cf365ec662ad | Gallette di riso con marmellata e frutta | colazione | steps: 2;richiesti5–8 | certo |
| b959174c-7d47-4492-bb93-cf365ec662ad | Gallette di riso con marmellata e frutta | colazione | steps_en: 2;richiesti5–8 | certo |
| baa6fe68-63d7-471a-8d68-a50c78c2adc3 | Patate al rosmarino | contorno | steps: 2;richiesti5–8 | certo |
| bbb81e98-489c-4a2a-a821-9239c68e3a26 | Pollo e carciofi in padella | secondo | steps: 3;richiesti5–8 | certo |
| bbbbbbbb-0000-0000-0000-000000000001 | Pane comune | contorno | steps: 1;richiesti5–8 | certo |
| bbbbbbbb-0000-0000-0000-000000000001 | Pane comune | contorno | steps_en: 1;richiesti5–8 | certo |
| bbde6b6d-af1c-4385-ab79-35858f9cca25 | Polpette di lenticchie in padella | secondo | steps: 4;richiesti5–8 | certo |
| bbde6b6d-af1c-4385-ab79-35858f9cca25 | Polpette di lenticchie in padella | secondo | steps_en: 4;richiesti5–8 | certo |
| be1f3dbc-88b4-420e-8d41-8827fd93a4ce | Baccalà con patate | secondo | steps: 3;richiesti5–8 | certo |
| c0000001-0000-0000-0000-000000000001 | Yogurt con cereali e banana | colazione | steps: 2;richiesti5–8 | certo |
| c0000001-0000-0000-0000-000000000001 | Yogurt con cereali e banana | colazione | steps_en: 2;richiesti5–8 | certo |
| c0000001-0000-0000-0000-000000000002 | Fette biscottate con marmellata | colazione | steps: 2;richiesti5–8 | certo |
| c0000001-0000-0000-0000-000000000002 | Fette biscottate con marmellata | colazione | steps_en: 2;richiesti5–8 | certo |
| c0000001-0000-0000-0000-000000000003 | Latte e cacao con pane | colazione | steps: 2;richiesti5–8 | certo |
| c0000001-0000-0000-0000-000000000003 | Latte e cacao con pane | colazione | steps_en: 2;richiesti5–8 | certo |
| c0000001-0000-0000-0000-000000000004 | Uova strapazzate con pane | colazione | steps: 2;richiesti5–8 | certo |
| c0000001-0000-0000-0000-000000000004 | Uova strapazzate con pane | colazione | steps_en: 2;richiesti5–8 | certo |
| c0000001-0000-0000-0000-000000000005 | Yogurt con mandorle e miele | colazione | steps: 2;richiesti5–8 | certo |
| c0000001-0000-0000-0000-000000000005 | Yogurt con mandorle e miele | colazione | steps_en: 2;richiesti5–8 | certo |
| c0000001-0000-0000-0000-000000000006 | Pane con ricotta e miele | colazione | steps: 2;richiesti5–8 | certo |
| c0000001-0000-0000-0000-000000000006 | Pane con ricotta e miele | colazione | steps_en: 2;richiesti5–8 | certo |
| c0000001-0000-0000-0000-000000000007 | Cereali con latte e kiwi | colazione | steps: 2;richiesti5–8 | certo |
| c0000001-0000-0000-0000-000000000007 | Cereali con latte e kiwi | colazione | steps_en: 2;richiesti5–8 | certo |
| c0000001-0000-0000-0000-000000000008 | Pane con mela e cannella | colazione | steps: 2;richiesti5–8 | certo |
| c0000001-0000-0000-0000-000000000008 | Pane con mela e cannella | colazione | steps_en: 2;richiesti5–8 | certo |
| c0000001-0000-0000-0000-000000000009 | Fette biscottate con ricotta e pera | colazione | steps: 2;richiesti5–8 | certo |
| c0000001-0000-0000-0000-000000000009 | Fette biscottate con ricotta e pera | colazione | steps_en: 2;richiesti5–8 | certo |
| c0000001-0000-0000-0000-000000000015 | Salmone selvaggio al forno con okra e salvia | secondo | steps: 2;richiesti5–8 | certo |
| c0000001-0000-0000-0000-000000000015 | Salmone selvaggio al forno con okra e salvia | secondo | steps_en: 10;richiesti5–8 | certo |
| c0000001-0000-0000-0000-000000000023 | Petto di tacchino al forno con peperone rosso e salvia | secondo | steps: 2;richiesti5–8 | certo |
| c0000001-0000-0000-0000-000000000023 | Petto di tacchino al forno con peperone rosso e salvia | secondo | steps_en: 9;richiesti5–8 | certo |
| c0000001-0000-0000-0000-000000000029 | Pollo al forno con rapa e salvia | secondo | steps: 2;richiesti5–8 | certo |
| c0000001-0000-0000-0000-000000000029 | Pollo al forno con rapa e salvia | secondo | steps_en: 10;richiesti5–8 | certo |
| c0000001-0000-0000-0000-000000000030 | Manzo magro al forno con zucca delicata e salvia | secondo | steps: 2;richiesti5–8 | certo |
| c0000001-0000-0000-0000-000000000030 | Manzo magro al forno con zucca delicata e salvia | secondo | steps_en: 10;richiesti5–8 | certo |
| c0000002-0000-0000-0000-000000000001 | Insalata di pomodori | contorno | steps: 2;richiesti5–8 | certo |
| c0000002-0000-0000-0000-000000000001 | Insalata di pomodori | contorno | steps_en: 2;richiesti5–8 | certo |
| c0000002-0000-0000-0000-000000000002 | Carote julienne | contorno | steps: 2;richiesti5–8 | certo |
| c0000002-0000-0000-0000-000000000002 | Carote julienne | contorno | steps_en: 2;richiesti5–8 | certo |
| c0000002-0000-0000-0000-000000000003 | Zucchine grigliate | contorno | steps: 2;richiesti5–8 | certo |
| c0000002-0000-0000-0000-000000000003 | Zucchine grigliate | contorno | steps_en: 2;richiesti5–8 | certo |
| c0000002-0000-0000-0000-000000000004 | Spinaci saltati | contorno | steps: 1;richiesti5–8 | certo |
| c0000002-0000-0000-0000-000000000004 | Spinaci saltati | contorno | steps_en: 1;richiesti5–8 | certo |
| c0000002-0000-0000-0000-000000000005 | Broccoli al vapore | contorno | steps: 2;richiesti5–8 | certo |
| c0000002-0000-0000-0000-000000000005 | Broccoli al vapore | contorno | steps_en: 2;richiesti5–8 | certo |
| c0000002-0000-0000-0000-000000000006 | Melanzane grigliate | contorno | steps: 2;richiesti5–8 | certo |
| c0000002-0000-0000-0000-000000000006 | Melanzane grigliate | contorno | steps_en: 2;richiesti5–8 | certo |
| c0000002-0000-0000-0000-000000000007 | Cavolfiore al forno | contorno | steps: 2;richiesti5–8 | certo |
| c0000002-0000-0000-0000-000000000007 | Cavolfiore al forno | contorno | steps_en: 2;richiesti5–8 | certo |
| c0000002-0000-0000-0000-000000000008 | Peperoni saltati | contorno | steps: 2;richiesti5–8 | certo |
| c0000002-0000-0000-0000-000000000008 | Peperoni saltati | contorno | steps_en: 2;richiesti5–8 | certo |
| c0000003-0000-0000-0000-000000000001 | Banana e mandorle | spuntino | steps: 1;richiesti5–8 | certo |
| c0000003-0000-0000-0000-000000000001 | Banana e mandorle | spuntino | steps_en: 1;richiesti5–8 | certo |
| c0000003-0000-0000-0000-000000000002 | Pera e noci | spuntino | steps: 1;richiesti5–8 | certo |
| c0000003-0000-0000-0000-000000000002 | Pera e noci | spuntino | steps_en: 1;richiesti5–8 | certo |
| c0000003-0000-0000-0000-000000000004 | Mela e mandorle | spuntino | steps: 1;richiesti5–8 | certo |
| c0000003-0000-0000-0000-000000000004 | Mela e mandorle | spuntino | steps_en: 1;richiesti5–8 | certo |
| c0000003-0000-0000-0000-000000000005 | 2 fette biscottate con marmellata | spuntino | steps: 1;richiesti5–8 | certo |
| c0000003-0000-0000-0000-000000000005 | 2 fette biscottate con marmellata | spuntino | steps_en: 1;richiesti5–8 | certo |
| c0000003-0000-0000-0000-000000000006 | Kiwi e yogurt | spuntino | steps: 1;richiesti5–8 | certo |
| c0000003-0000-0000-0000-000000000006 | Kiwi e yogurt | spuntino | steps_en: 1;richiesti5–8 | certo |
| c0000003-0000-0000-0000-000000000007 | Arancia e mandorle | spuntino | steps: 1;richiesti5–8 | certo |
| c0000003-0000-0000-0000-000000000007 | Arancia e mandorle | spuntino | steps_en: 1;richiesti5–8 | certo |
| c0000004-0000-0000-0000-000000000002 | Cioccolato fondente | dolce | steps: 1;richiesti5–8 | certo |
| c0000004-0000-0000-0000-000000000002 | Cioccolato fondente | dolce | steps_en: 1;richiesti5–8 | certo |
| c0000004-0000-0000-0000-000000000003 | Mela cotta con cannella | dolce | steps: 2;richiesti5–8 | certo |
| c0000004-0000-0000-0000-000000000003 | Mela cotta con cannella | dolce | steps_en: 2;richiesti5–8 | certo |
| c0000004-0000-0000-0000-000000000004 | Yogurt con miele e mandorle | dolce | steps: 2;richiesti5–8 | certo |
| c0000004-0000-0000-0000-000000000004 | Yogurt con miele e mandorle | dolce | steps_en: 2;richiesti5–8 | certo |
| c0000004-0000-0000-0000-000000000005 | Macedonia di frutta | dolce | steps: 2;richiesti5–8 | certo |
| c0000004-0000-0000-0000-000000000005 | Macedonia di frutta | dolce | steps_en: 2;richiesti5–8 | certo |
| c0000004-0000-0000-0000-000000000006 | Budino al cacao | dolce | steps: 2;richiesti5–8 | certo |
| c0000004-0000-0000-0000-000000000006 | Budino al cacao | dolce | steps_en: 2;richiesti5–8 | certo |
| c0000004-0000-0000-0000-000000000007 | Pere al forno | dolce | steps: 2;richiesti5–8 | certo |
| c0000004-0000-0000-0000-000000000007 | Pere al forno | dolce | steps_en: 2;richiesti5–8 | certo |
| c0000004-0000-0000-0000-000000000008 | Frittelle di mele | dolce | steps: 2;richiesti5–8 | certo |
| c0000004-0000-0000-0000-000000000008 | Frittelle di mele | dolce | steps_en: 2;richiesti5–8 | certo |
| c0000004-0000-0000-0000-000000000009 | Crema al cioccolato | dolce | steps: 2;richiesti5–8 | certo |
| c0000004-0000-0000-0000-000000000009 | Crema al cioccolato | dolce | steps_en: 2;richiesti5–8 | certo |
| c0013da8-5988-4dbf-9b3b-e6be89ffe149 | Sgombro al limone in padella | secondo | steps: 4;richiesti5–8 | certo |
| c1000001-0000-0000-0000-000000000003 | Polenta con funghi champignon | primo | steps: 2;richiesti5–8 | certo |
| c1000001-0000-0000-0000-000000000003 | Polenta con funghi champignon | primo | steps_en: 2;richiesti5–8 | certo |
| c1000001-0000-0000-0000-000000000004 | Pasta con fave e pecorino | primo | steps: 2;richiesti5–8 | certo |
| c1000001-0000-0000-0000-000000000004 | Pasta con fave e pecorino | primo | steps_en: 2;richiesti5–8 | certo |
| c1000001-0000-0000-0000-000000000005 | Riso con lupini e verdure | primo | steps: 2;richiesti5–8 | certo |
| c1000001-0000-0000-0000-000000000005 | Riso con lupini e verdure | primo | steps_en: 2;richiesti5–8 | certo |
| c1000001-0000-0000-0000-000000000010 | Orzo con cavolo rapa | primo | steps: 3;richiesti5–8 | certo |
| c1000001-0000-0000-0000-000000000010 | Orzo con cavolo rapa | primo | steps_en: 3;richiesti5–8 | certo |
| c1000001-0000-0000-0000-000000000012 | Risotto agli scampi | primo | steps: 2;richiesti5–8 | certo |
| c1000001-0000-0000-0000-000000000012 | Risotto agli scampi | primo | steps_en: 2;richiesti5–8 | certo |
| c1000001-0000-0000-0000-000000000013 | Pasta con granchio | primo | steps: 2;richiesti5–8 | certo |
| c1000001-0000-0000-0000-000000000013 | Pasta con granchio | primo | steps_en: 2;richiesti5–8 | certo |
| c1000001-0000-0000-0000-000000000015 | Riso con topinambur | primo | steps: 3;richiesti5–8 | certo |
| c1000001-0000-0000-0000-000000000015 | Riso con topinambur | primo | steps_en: 3;richiesti5–8 | certo |
| c1000001-0000-0000-0000-000000000016 | Farro con pastinaca | primo | steps: 3;richiesti5–8 | certo |
| c1000001-0000-0000-0000-000000000016 | Farro con pastinaca | primo | steps_en: 3;richiesti5–8 | certo |
| c1000001-0000-0000-0000-000000000017 | Pasta con crescione e limone | primo | steps: 2;richiesti5–8 | certo |
| c1000001-0000-0000-0000-000000000017 | Pasta con crescione e limone | primo | steps_en: 2;richiesti5–8 | certo |
| c1000001-0000-0000-0000-000000000018 | Riso con valeriana e noci | primo | steps: 2;richiesti5–8 | certo |
| c1000001-0000-0000-0000-000000000018 | Riso con valeriana e noci | primo | steps_en: 2;richiesti5–8 | certo |
| c1000001-0000-0000-0000-000000000019 | Couscous con cicoria | primo | steps: 2;richiesti5–8 | certo |
| c1000001-0000-0000-0000-000000000019 | Couscous con cicoria | primo | steps_en: 2;richiesti5–8 | certo |
| c1000001-0000-0000-0000-000000000020 | Orzo con taccole | primo | steps: 3;richiesti5–8 | certo |
| c1000001-0000-0000-0000-000000000020 | Orzo con taccole | primo | steps_en: 3;richiesti5–8 | certo |
| c1000001-0000-0000-0000-000000000036 | Polenta con verdure al forno | primo | steps: 1;richiesti5–8 | certo |
| c1000001-0000-0000-0000-000000000036 | Polenta con verdure al forno | primo | steps_en: 1;richiesti5–8 | certo |
| c2000001-0000-0000-0000-000000000003 | Nasello al forno | secondo | steps: 2;richiesti5–8 | certo |
| c2000001-0000-0000-0000-000000000003 | Nasello al forno | secondo | steps_en: 9;richiesti5–8 | certo |
| c2000001-0000-0000-0000-000000000005 | Rombo al cartoccio | secondo | steps: 2;richiesti5–8 | certo |
| c2000001-0000-0000-0000-000000000005 | Rombo al cartoccio | secondo | steps_en: 10;richiesti5–8 | certo |
| c2000001-0000-0000-0000-000000000009 | Gamberetti in insalata | secondo | steps: 2;richiesti5–8 | certo |
| c2000001-0000-0000-0000-000000000009 | Gamberetti in insalata | secondo | steps_en: 10;richiesti5–8 | certo |
| c2000001-0000-0000-0000-000000000017 | Cinghiale in umido | secondo | steps: 2;richiesti5–8 | certo |
| c2000001-0000-0000-0000-000000000017 | Cinghiale in umido | secondo | steps_en: 2;richiesti5–8 | certo |
| c2000001-0000-0000-0000-000000000018 | Fegato di vitello con cipolle | secondo | steps: 2;richiesti5–8 | certo |
| c2000001-0000-0000-0000-000000000018 | Fegato di vitello con cipolle | secondo | steps_en: 2;richiesti5–8 | certo |
| c2000001-0000-0000-0000-000000000041 | Vitello magro con crescione e maggiorana | secondo | steps: 2;richiesti5–8 | certo |
| c2000001-0000-0000-0000-000000000041 | Vitello magro con crescione e maggiorana | secondo | steps_en: 2;richiesti5–8 | certo |
| c2000001-0000-0000-0000-000000000042 | Platessa con crescione e maggiorana | secondo | steps: 2;richiesti5–8 | certo |
| c2000001-0000-0000-0000-000000000042 | Platessa con crescione e maggiorana | secondo | steps_en: 2;richiesti5–8 | certo |
| c2000001-0000-0000-0000-000000000049 | Platessa con porro e timo | secondo | steps: 2;richiesti5–8 | certo |
| c2000001-0000-0000-0000-000000000049 | Platessa con porro e timo | secondo | steps_en: 2;richiesti5–8 | certo |
| c2000001-0000-0000-0000-000000000051 | Vitello magro con rape rosse e maggiorana | secondo | steps: 2;richiesti5–8 | certo |
| c2000001-0000-0000-0000-000000000051 | Vitello magro con rape rosse e maggiorana | secondo | steps_en: 2;richiesti5–8 | certo |
| c2000001-0000-0000-0000-000000000052 | Petto di anatra con cavolini di Bruxelles e rosmarino | secondo | steps: 2;richiesti5–8 | certo |
| c2000001-0000-0000-0000-000000000052 | Petto di anatra con cavolini di Bruxelles e rosmarino | secondo | steps_en: 2;richiesti5–8 | certo |
| c2000001-0000-0000-0000-000000000054 | Capesante con cavolini di Bruxelles e salvia | secondo | steps: 2;richiesti5–8 | certo |
| c2000001-0000-0000-0000-000000000054 | Capesante con cavolini di Bruxelles e salvia | secondo | steps_en: 2;richiesti5–8 | certo |
| c2000001-0000-0000-0000-000000000055 | Vitello magro con indivia e timo | secondo | steps: 2;richiesti5–8 | certo |
| c2000001-0000-0000-0000-000000000055 | Vitello magro con indivia e timo | secondo | steps_en: 2;richiesti5–8 | certo |
| c2000001-0000-0000-0000-000000000058 | Merluzzo con indivia e timo | secondo | steps: 2;richiesti5–8 | certo |
| c2000001-0000-0000-0000-000000000058 | Merluzzo con indivia e timo | secondo | steps_en: 2;richiesti5–8 | certo |
| c2000001-0000-0000-0000-000000000061 | Platessa con rape rosse e rosmarino | secondo | steps: 2;richiesti5–8 | certo |
| c2000001-0000-0000-0000-000000000061 | Platessa con rape rosse e rosmarino | secondo | steps_en: 2;richiesti5–8 | certo |
| c2000001-0000-0000-0000-000000000065 | Vitello magro con crescione e rosmarino | secondo | steps: 2;richiesti5–8 | certo |
| c2000001-0000-0000-0000-000000000065 | Vitello magro con crescione e rosmarino | secondo | steps_en: 2;richiesti5–8 | certo |
| c2f735ae-fa17-43f1-99e1-1bb3d8c096ef | Mela | colazione | steps: 1;richiesti5–8 | certo |
| c2f735ae-fa17-43f1-99e1-1bb3d8c096ef | Mela | colazione | steps_en: 1;richiesti5–8 | certo |
| c3000001-0000-0000-0000-000000000001 | Cavolo rapa saltato | contorno | steps: 1;richiesti5–8 | certo |
| c3000001-0000-0000-0000-000000000001 | Cavolo rapa saltato | contorno | steps_en: 1;richiesti5–8 | certo |
| c3000001-0000-0000-0000-000000000002 | Crescione in insalata | contorno | steps: 1;richiesti5–8 | certo |
| c3000001-0000-0000-0000-000000000002 | Crescione in insalata | contorno | steps_en: 1;richiesti5–8 | certo |
| c3000001-0000-0000-0000-000000000003 | Valeriana con noci | contorno | steps: 1;richiesti5–8 | certo |
| c3000001-0000-0000-0000-000000000003 | Valeriana con noci | contorno | steps_en: 1;richiesti5–8 | certo |
| c3000001-0000-0000-0000-000000000004 | Indivia ripassata | contorno | steps: 1;richiesti5–8 | certo |
| c3000001-0000-0000-0000-000000000004 | Indivia ripassata | contorno | steps_en: 1;richiesti5–8 | certo |
| c3000001-0000-0000-0000-000000000005 | Cicoria ripassata | contorno | steps: 1;richiesti5–8 | certo |
| c3000001-0000-0000-0000-000000000005 | Cicoria ripassata | contorno | steps_en: 1;richiesti5–8 | certo |
| c3000001-0000-0000-0000-000000000006 | Taccole saltate | contorno | steps: 1;richiesti5–8 | certo |
| c3000001-0000-0000-0000-000000000006 | Taccole saltate | contorno | steps_en: 1;richiesti5–8 | certo |
| c3000001-0000-0000-0000-000000000007 | Pastinaca al forno | contorno | steps: 1;richiesti5–8 | certo |
| c3000001-0000-0000-0000-000000000007 | Pastinaca al forno | contorno | steps_en: 1;richiesti5–8 | certo |
| c3000001-0000-0000-0000-000000000008 | Topinambur saltato | contorno | steps: 1;richiesti5–8 | certo |
| c3000001-0000-0000-0000-000000000008 | Topinambur saltato | contorno | steps_en: 1;richiesti5–8 | certo |
| c3000001-0000-0000-0000-000000000009 | Ravanelli in insalata | contorno | steps: 1;richiesti5–8 | certo |
| c3000001-0000-0000-0000-000000000009 | Ravanelli in insalata | contorno | steps_en: 1;richiesti5–8 | certo |
| c3000001-0000-0000-0000-000000000010 | Scalogno stufato | contorno | steps: 1;richiesti5–8 | certo |
| c3000001-0000-0000-0000-000000000010 | Scalogno stufato | contorno | steps_en: 1;richiesti5–8 | certo |
| c3000001-0000-0000-0000-000000000011 | Funghi porcini trifolati | contorno | steps: 1;richiesti5–8 | certo |
| c3000001-0000-0000-0000-000000000011 | Funghi porcini trifolati | contorno | steps_en: 1;richiesti5–8 | certo |
| c3000001-0000-0000-0000-000000000012 | Funghi champignon trifolati | contorno | steps: 1;richiesti5–8 | certo |
| c3000001-0000-0000-0000-000000000012 | Funghi champignon trifolati | contorno | steps_en: 1;richiesti5–8 | certo |
| c3000001-0000-0000-0000-000000000015 | Melagrana e finocchi | contorno | steps: 1;richiesti5–8 | certo |
| c3000001-0000-0000-0000-000000000015 | Melagrana e finocchi | contorno | steps_en: 1;richiesti5–8 | certo |
| c4000001-0000-0000-0000-000000000003 | Yogurt magro con lamponi | colazione | steps: 1;richiesti5–8 | certo |
| c4000001-0000-0000-0000-000000000003 | Yogurt magro con lamponi | colazione | steps_en: 1;richiesti5–8 | certo |
| c4000001-0000-0000-0000-000000000005 | Avena con mirtilli | colazione | steps: 1;richiesti5–8 | certo |
| c4000001-0000-0000-0000-000000000005 | Avena con mirtilli | colazione | steps_en: 1;richiesti5–8 | certo |
| c4000001-0000-0000-0000-000000000006 | Pane con miele e noci | colazione | steps: 1;richiesti5–8 | certo |
| c4000001-0000-0000-0000-000000000006 | Pane con miele e noci | colazione | steps_en: 1;richiesti5–8 | certo |
| c4000001-0000-0000-0000-000000000007 | Yogurt con more | colazione | steps: 1;richiesti5–8 | certo |
| c4000001-0000-0000-0000-000000000007 | Yogurt con more | colazione | steps_en: 1;richiesti5–8 | certo |
| c4000001-0000-0000-0000-000000000008 | Pane integrale con marmellata | colazione | steps: 1;richiesti5–8 | certo |
| c4000001-0000-0000-0000-000000000008 | Pane integrale con marmellata | colazione | steps_en: 1;richiesti5–8 | certo |
| c4000001-0000-0000-0000-000000000012 | Yogurt con uvetta e nocciole | colazione | steps: 1;richiesti5–8 | certo |
| c4000001-0000-0000-0000-000000000012 | Yogurt con uvetta e nocciole | colazione | steps_en: 1;richiesti5–8 | certo |
| c4000001-0000-0000-0000-000000000015 | Succo darancia con pane | colazione | steps: 1;richiesti5–8 | certo |
| c4000001-0000-0000-0000-000000000015 | Succo darancia con pane | colazione | steps_en: 1;richiesti5–8 | certo |
| c43dcafd-8ef9-4a47-b42f-9caaaa27b1a7 | Cavolfiore al forno | contorno | steps: 2;richiesti5–8 | certo |
| c5000001-0000-0000-0000-000000000001 | Anguria fresca | spuntino | steps: 1;richiesti5–8 | certo |
| c5000001-0000-0000-0000-000000000001 | Anguria fresca | spuntino | steps_en: 1;richiesti5–8 | certo |
| c5000001-0000-0000-0000-000000000002 | Melone fresco | spuntino | steps: 1;richiesti5–8 | certo |
| c5000001-0000-0000-0000-000000000002 | Melone fresco | spuntino | steps_en: 1;richiesti5–8 | certo |
| c5000001-0000-0000-0000-000000000003 | Lamponi freschi | spuntino | steps: 1;richiesti5–8 | certo |
| c5000001-0000-0000-0000-000000000003 | Lamponi freschi | spuntino | steps_en: 1;richiesti5–8 | certo |
| c5000001-0000-0000-0000-000000000004 | Mirtilli freschi | spuntino | steps: 1;richiesti5–8 | certo |
| c5000001-0000-0000-0000-000000000004 | Mirtilli freschi | spuntino | steps_en: 1;richiesti5–8 | certo |
| c5000001-0000-0000-0000-000000000005 | More fresche | spuntino | steps: 1;richiesti5–8 | certo |
| c5000001-0000-0000-0000-000000000005 | More fresche | spuntino | steps_en: 1;richiesti5–8 | certo |
| c5000001-0000-0000-0000-000000000006 | Pistacchi | spuntino | steps: 1;richiesti5–8 | certo |
| c5000001-0000-0000-0000-000000000006 | Pistacchi | spuntino | steps_en: 1;richiesti5–8 | certo |
| c5000001-0000-0000-0000-000000000007 | Anacardi | spuntino | steps: 1;richiesti5–8 | certo |
| c5000001-0000-0000-0000-000000000007 | Anacardi | spuntino | steps_en: 1;richiesti5–8 | certo |
| c5000001-0000-0000-0000-000000000008 | Nocciole | spuntino | steps: 1;richiesti5–8 | certo |
| c5000001-0000-0000-0000-000000000008 | Nocciole | spuntino | steps_en: 1;richiesti5–8 | certo |
| c5000001-0000-0000-0000-000000000009 | Datteri | spuntino | steps: 1;richiesti5–8 | certo |
| c5000001-0000-0000-0000-000000000009 | Datteri | spuntino | steps_en: 1;richiesti5–8 | certo |
| c5000001-0000-0000-0000-000000000010 | Fichi secchi | spuntino | steps: 1;richiesti5–8 | certo |
| c5000001-0000-0000-0000-000000000010 | Fichi secchi | spuntino | steps_en: 1;richiesti5–8 | certo |
| c5000001-0000-0000-0000-000000000011 | Albicocche secche e mandorle | spuntino | steps: 1;richiesti5–8 | certo |
| c5000001-0000-0000-0000-000000000011 | Albicocche secche e mandorle | spuntino | steps_en: 1;richiesti5–8 | certo |
| c5000001-0000-0000-0000-000000000012 | Uvetta e noci | spuntino | steps: 1;richiesti5–8 | certo |
| c5000001-0000-0000-0000-000000000012 | Uvetta e noci | spuntino | steps_en: 1;richiesti5–8 | certo |
| c5000001-0000-0000-0000-000000000013 | Cocco fresco | spuntino | steps: 1;richiesti5–8 | certo |
| c5000001-0000-0000-0000-000000000013 | Cocco fresco | spuntino | steps_en: 1;richiesti5–8 | certo |
| c5000001-0000-0000-0000-000000000014 | Clementine | spuntino | steps: 1;richiesti5–8 | certo |
| c5000001-0000-0000-0000-000000000014 | Clementine | spuntino | steps_en: 1;richiesti5–8 | certo |
| c5000001-0000-0000-0000-000000000015 | Melagrana | spuntino | steps: 1;richiesti5–8 | certo |
| c5000001-0000-0000-0000-000000000015 | Melagrana | spuntino | steps_en: 1;richiesti5–8 | certo |
| c6000001-0000-0000-0000-000000000004 | Datteri ripieni di mascarpone | dolce | steps: 4;richiesti5–8 | certo |
| c6000001-0000-0000-0000-000000000004 | Datteri ripieni di mascarpone | dolce | steps_en: 4;richiesti5–8 | certo |
| c6000001-0000-0000-0000-000000000007 | Yogurt con fichi secchi | dolce | steps: 4;richiesti5–8 | certo |
| c6000001-0000-0000-0000-000000000007 | Yogurt con fichi secchi | dolce | steps_en: 4;richiesti5–8 | certo |
| c6059f08-b918-4137-9e01-d167c0d66e42 | Macedonia con yogurt di soia | colazione | steps: 2;richiesti5–8 | certo |
| c6059f08-b918-4137-9e01-d167c0d66e42 | Macedonia con yogurt di soia | colazione | steps_en: 2;richiesti5–8 | certo |
| c860e56f-6d76-4154-b1bd-bcd399ae30f4 | Polpette di ceci | secondo | steps: 4;richiesti5–8 | certo |
| c860e56f-6d76-4154-b1bd-bcd399ae30f4 | Polpette di ceci | secondo | steps_en: 4;richiesti5–8 | certo |
| c9311f2b-1808-49b4-b040-7fbe8b3fce5f | Latte | colazione | steps: 1;richiesti5–8 | certo |
| c9311f2b-1808-49b4-b040-7fbe8b3fce5f | Latte | colazione | steps_en: 1;richiesti5–8 | certo |
| cccccccc-0000-0000-0000-000000000001 | Yogurt e mela | spuntino | steps: 2;richiesti5–8 | certo |
| cccccccc-0000-0000-0000-000000000001 | Yogurt e mela | spuntino | steps_en: 2;richiesti5–8 | certo |
| cccccccc-0000-0000-0000-000000000002 | Yogurt e arancia | spuntino | steps: 2;richiesti5–8 | certo |
| cccccccc-0000-0000-0000-000000000002 | Yogurt e arancia | spuntino | steps_en: 2;richiesti5–8 | certo |
| cccccccc-0000-0000-0000-000000000003 | Yogurt e kiwi | spuntino | steps: 2;richiesti5–8 | certo |
| cccccccc-0000-0000-0000-000000000003 | Yogurt e kiwi | spuntino | steps_en: 2;richiesti5–8 | certo |
| d08437a4-b1fb-45eb-bc97-ccf8c9460f82 | Broccoli aglio e peperoncino | contorno | steps: 2;richiesti5–8 | certo |
| d09cc220-65b4-4e13-8c06-81200150b6b7 | Polpo e patate | secondo | steps: 2;richiesti5–8 | certo |
| d1000001-0000-0000-0000-000000000001 | Pasta con lenticchie rosse | primo | steps: 2;richiesti5–8 | certo |
| d1000001-0000-0000-0000-000000000001 | Pasta con lenticchie rosse | primo | steps_en: 2;richiesti5–8 | certo |
| d1000001-0000-0000-0000-000000000006 | Polenta di mais con funghi | primo | steps: 2;richiesti5–8 | certo |
| d1000001-0000-0000-0000-000000000006 | Polenta di mais con funghi | primo | steps_en: 2;richiesti5–8 | certo |
| d1000001-0000-0000-0000-000000000007 | Cereali con latte di mandorla | colazione | steps: 1;richiesti5–8 | certo |
| d1000001-0000-0000-0000-000000000007 | Cereali con latte di mandorla | colazione | steps_en: 1;richiesti5–8 | certo |
| d1000001-0000-0000-0000-000000000008 | Cereali con latte di soia | colazione | steps: 1;richiesti5–8 | certo |
| d1000001-0000-0000-0000-000000000008 | Cereali con latte di soia | colazione | steps_en: 1;richiesti5–8 | certo |
| d1000001-0000-0000-0000-000000000010 | Yogurt di soia con frutta | colazione | steps: 1;richiesti5–8 | certo |
| d1000001-0000-0000-0000-000000000010 | Yogurt di soia con frutta | colazione | steps_en: 1;richiesti5–8 | certo |
| d1000001-0000-0000-0000-000000000012 | Pane carasau con pomodoro | colazione | steps: 2;richiesti5–8 | certo |
| d1000001-0000-0000-0000-000000000012 | Pane carasau con pomodoro | colazione | steps_en: 2;richiesti5–8 | certo |
| d1000001-0000-0000-0000-000000000013 | Friselle con pomodoro e origano | colazione | steps: 2;richiesti5–8 | certo |
| d1000001-0000-0000-0000-000000000013 | Friselle con pomodoro e origano | colazione | steps_en: 2;richiesti5–8 | certo |
| d1000001-0000-0000-0000-000000000020 | Tonno fresco con friselle | secondo | steps: 2;richiesti5–8 | certo |
| d1000001-0000-0000-0000-000000000020 | Tonno fresco con friselle | secondo | steps_en: 9;richiesti5–8 | certo |
| d3c6cf5e-69e5-4683-abd3-85d86d8f830a | Zuppa di lenticchie | secondo | steps: 2;richiesti5–8 | certo |
| d458356c-24b6-4175-b4d4-b0677ca05fe8 | Branzino al limone in padella | secondo | steps: 4;richiesti5–8 | certo |
| d4a4ccda-9773-4393-a4a4-5d9225a0258c | Gamberi e zucchine in padella | secondo | steps: 2;richiesti5–8 | certo |
| d60d204e-35a1-4d24-98d5-fd3c18cf9dcd | Zucchine trifolate | contorno | steps: 2;richiesti5–8 | certo |
| d6a402c0-978c-4327-a687-d908b4a98ecf | Pera | colazione | steps: 1;richiesti5–8 | certo |
| d6a402c0-978c-4327-a687-d908b4a98ecf | Pera | colazione | steps_en: 1;richiesti5–8 | certo |
| d8d806b9-aa31-4653-9122-3a7bed583cba | Maiale e mele in padella | secondo | steps: 2;richiesti5–8 | certo |
| dbe51147-6b61-4fad-bee3-f0ac86821226 | Cozze al pomodoro | secondo | steps: 2;richiesti5–8 | certo |
| dddddddd-0000-0000-0000-000000000001 | Insalata mista | contorno | steps: 4;richiesti5–8 | certo |
| dddddddd-0000-0000-0000-000000000001 | Insalata mista | contorno | steps_en: 4;richiesti5–8 | certo |
| e0d04f92-2280-4eaf-9704-027b1f50d34e | Bevanda vegetale con fiocchi di mais senza glutine | colazione | steps: 2;richiesti5–8 | certo |
| e0d04f92-2280-4eaf-9704-027b1f50d34e | Bevanda vegetale con fiocchi di mais senza glutine | colazione | steps_en: 2;richiesti5–8 | certo |
| e1111111-0000-0000-0000-000000000001 | Farro con verdure e carciofi | primo | steps: 4;richiesti5–8 | certo |
| e1111111-0000-0000-0000-000000000001 | Farro con verdure e carciofi | primo | steps_en: 4;richiesti5–8 | certo |
| e1111111-0000-0000-0000-000000000002 | Riso con zucca e funghi | primo | steps: 3;richiesti5–8 | certo |
| e1111111-0000-0000-0000-000000000002 | Riso con zucca e funghi | primo | steps_en: 3;richiesti5–8 | certo |
| e1111111-0000-0000-0000-000000000003 | Pasta con melanzane e pomodoro | primo | steps: 3;richiesti5–8 | certo |
| e1111111-0000-0000-0000-000000000003 | Pasta con melanzane e pomodoro | primo | steps_en: 3;richiesti5–8 | certo |
| e1111111-0000-0000-0000-000000000004 | Lenticchie in umido con carote | primo | steps: 3;richiesti5–8 | certo |
| e1111111-0000-0000-0000-000000000004 | Lenticchie in umido con carote | primo | steps_en: 3;richiesti5–8 | certo |
| e1111111-0000-0000-0000-000000000005 | Pasta con broccoli e peperoncino | primo | steps: 3;richiesti5–8 | certo |
| e1111111-0000-0000-0000-000000000005 | Pasta con broccoli e peperoncino | primo | steps_en: 3;richiesti5–8 | certo |
| e2222222-0000-0000-0000-000000000001 | Gamberi con zucchine | secondo | steps: 3;richiesti5–8 | certo |
| e2222222-0000-0000-0000-000000000001 | Gamberi con zucchine | secondo | steps_en: 3;richiesti5–8 | certo |
| e2222222-0000-0000-0000-000000000002 | Trota al forno con asparagi | secondo | steps: 3;richiesti5–8 | certo |
| e2222222-0000-0000-0000-000000000002 | Trota al forno con asparagi | secondo | steps_en: 3;richiesti5–8 | certo |
| e2222222-0000-0000-0000-000000000004 | Petto di tacchino con cavolo | secondo | steps: 3;richiesti5–8 | certo |
| e2222222-0000-0000-0000-000000000004 | Petto di tacchino con cavolo | secondo | steps_en: 3;richiesti5–8 | certo |
| e45adac9-002d-497e-88a9-172e175373e6 | Frittata di broccoli | secondo | steps: 4;richiesti5–8 | certo |
| e45adac9-002d-497e-88a9-172e175373e6 | Frittata di broccoli | secondo | steps_en: 4;richiesti5–8 | certo |
| e47bf4f2-ef8d-41f2-b22f-85096a8ad5ed | Pomodori al forno | contorno | steps: 2;richiesti5–8 | certo |
| e58925ab-a8f7-43c3-8363-7ae436c3a878 | Purè di patate leggero | contorno | steps: 2;richiesti5–8 | certo |
| e58925ab-a8f7-43c3-8363-7ae436c3a878 | Purè di patate leggero | contorno | steps_en: 2;richiesti5–8 | certo |
| e61a45ed-8bab-4bfb-a367-c6fe0f635e8d | Sardine gratinate veloci | secondo | steps: 3;richiesti5–8 | certo |
| e63b3c63-6e30-483b-b1c4-52a0c26bd687 | Cannellini all'aceto rosso con cipolla e pomodorini | secondo | steps: 3;richiesti5–8 | certo |
| e6b06e0c-bc5d-4d3a-a09e-9eb3d2a5ae20 | Gamberi e finocchi | secondo | steps: 2;richiesti5–8 | certo |
| eb83768a-b432-4e0b-a924-cb68c857d1ac | Caponata leggera | contorno | steps: 2;richiesti5–8 | certo |
| eb96b3a3-655b-40ae-9c4c-b3910936bf93 | Latte di soia | colazione | steps: 1;richiesti5–8 | certo |
| eb96b3a3-655b-40ae-9c4c-b3910936bf93 | Latte di soia | colazione | steps_en: 1;richiesti5–8 | certo |
| ebd4c848-3fd5-42f1-8fb2-2beeb71f7118 | Cavolfiore gratinato al forno | contorno | steps: 4;richiesti5–8 | certo |
| ebd4c848-3fd5-42f1-8fb2-2beeb71f7118 | Cavolfiore gratinato al forno | contorno | steps_en: 4;richiesti5–8 | certo |
| ecddb9b8-6aaf-44de-aebc-fee009e7a509 | Lenticchie e spinaci in padella | secondo | steps: 2;richiesti5–8 | certo |
| ecea7040-3068-44f2-b4f6-ead15fe4b5d5 | Cereali da colazione | colazione | steps: 1;richiesti5–8 | certo |
| ecea7040-3068-44f2-b4f6-ead15fe4b5d5 | Cereali da colazione | colazione | steps_en: 1;richiesti5–8 | certo |
| eef92929-8545-46bb-8525-6b4d1fe05850 | Fagioli rossi al rosmarino | secondo | steps: 2;richiesti5–8 | certo |
| f1000001-0000-0000-0000-000000000001 | Farro con zucca e funghi | primo | steps: 3;richiesti5–8 | certo |
| f1000001-0000-0000-0000-000000000001 | Farro con zucca e funghi | primo | steps_en: 3;richiesti5–8 | certo |
| f1000001-0000-0000-0000-000000000002 | Ceci e patate al forno | primo | steps: 3;richiesti5–8 | certo |
| f1000001-0000-0000-0000-000000000002 | Ceci e patate al forno | primo | steps_en: 3;richiesti5–8 | certo |
| f1000001-0000-0000-0000-000000000003 | Riso con carciofi | primo | steps: 3;richiesti5–8 | certo |
| f1000001-0000-0000-0000-000000000003 | Riso con carciofi | primo | steps_en: 3;richiesti5–8 | certo |
| f1000001-0000-0000-0000-000000000004 | Pasta con zucchine e mandorle | primo | steps: 3;richiesti5–8 | certo |
| f1000001-0000-0000-0000-000000000004 | Pasta con zucchine e mandorle | primo | steps_en: 3;richiesti5–8 | certo |
| f1000001-0000-0000-0000-000000000005 | Lenticchie con pomodoro | primo | steps: 3;richiesti5–8 | certo |
| f1000001-0000-0000-0000-000000000005 | Lenticchie con pomodoro | primo | steps_en: 3;richiesti5–8 | certo |
| f1000001-0000-0000-0000-000000000006 | Pasta con melanzane e peperoni | primo | steps: 3;richiesti5–8 | certo |
| f1000001-0000-0000-0000-000000000006 | Pasta con melanzane e peperoni | primo | steps_en: 3;richiesti5–8 | certo |
| f1000001-0000-0000-0000-000000000008 | Riso con spinaci e parmigiano | primo | steps: 3;richiesti5–8 | certo |
| f1000001-0000-0000-0000-000000000008 | Riso con spinaci e parmigiano | primo | steps_en: 3;richiesti5–8 | certo |
| f2000001-0000-0000-0000-000000000002 | Pollo con funghi | secondo | steps: 2;richiesti5–8 | certo |
| f2000001-0000-0000-0000-000000000002 | Pollo con funghi | secondo | steps_en: 2;richiesti5–8 | certo |
| f2000001-0000-0000-0000-000000000004 | Salmone con zucca | secondo | steps: 2;richiesti5–8 | certo |
| f2000001-0000-0000-0000-000000000004 | Salmone con zucca | secondo | steps_en: 2;richiesti5–8 | certo |
| f2000001-0000-0000-0000-000000000006 | Gamberi con pomodorini | secondo | steps: 2;richiesti5–8 | certo |
| f2000001-0000-0000-0000-000000000006 | Gamberi con pomodorini | secondo | steps_en: 2;richiesti5–8 | certo |
| f24ba93b-9419-46ec-b099-bed3a3572125 | Biscotti secchi | colazione | steps: 1;richiesti5–8 | certo |
| f24ba93b-9419-46ec-b099-bed3a3572125 | Biscotti secchi | colazione | steps_en: 1;richiesti5–8 | certo |
| f27a67f4-1547-4455-8e6d-07b33f2ed596 | Pollo al limone e spinaci | secondo | steps: 3;richiesti5–8 | certo |
| f3000001-0000-0000-0000-000000000001 | Carciofi trifolati | contorno | steps: 2;richiesti5–8 | certo |
| f3000001-0000-0000-0000-000000000001 | Carciofi trifolati | contorno | steps_en: 2;richiesti5–8 | certo |
| f3000001-0000-0000-0000-000000000002 | Funghi trifolati | contorno | steps: 2;richiesti5–8 | certo |
| f3000001-0000-0000-0000-000000000002 | Funghi trifolati | contorno | steps_en: 2;richiesti5–8 | certo |
| f3000001-0000-0000-0000-000000000003 | Cavolo saltato | contorno | steps: 2;richiesti5–8 | certo |
| f3000001-0000-0000-0000-000000000003 | Cavolo saltato | contorno | steps_en: 2;richiesti5–8 | certo |
| f3000001-0000-0000-0000-000000000004 | Zucca al forno | contorno | steps: 2;richiesti5–8 | certo |
| f3000001-0000-0000-0000-000000000004 | Zucca al forno | contorno | steps_en: 2;richiesti5–8 | certo |
| f3000001-0000-0000-0000-000000000005 | Cipolle stufate | contorno | steps: 2;richiesti5–8 | certo |
| f3000001-0000-0000-0000-000000000005 | Cipolle stufate | contorno | steps_en: 2;richiesti5–8 | certo |
| f3000001-0000-0000-0000-000000000006 | Patate al forno | contorno | steps: 2;richiesti5–8 | certo |
| f3000001-0000-0000-0000-000000000006 | Patate al forno | contorno | steps_en: 2;richiesti5–8 | certo |
| f3000001-0000-0000-0000-000000000007 | Insalata di carote e arance | contorno | steps: 3;richiesti5–8 | certo |
| f3000001-0000-0000-0000-000000000007 | Insalata di carote e arance | contorno | steps_en: 3;richiesti5–8 | certo |
| f3000001-0000-0000-0000-000000000008 | Melanzane al forno | contorno | steps: 2;richiesti5–8 | certo |
| f3000001-0000-0000-0000-000000000008 | Melanzane al forno | contorno | steps_en: 2;richiesti5–8 | certo |
| f3000001-0000-0000-0000-000000000010 | Zucchine e carote julienne | contorno | steps: 2;richiesti5–8 | certo |
| f3000001-0000-0000-0000-000000000010 | Zucchine e carote julienne | contorno | steps_en: 2;richiesti5–8 | certo |
| f32a0ec0-bd0b-431a-8bcb-850d44a659f7 | Piselli e uova alla romana | secondo | steps: 4;richiesti5–8 | certo |
| f32a0ec0-bd0b-431a-8bcb-850d44a659f7 | Piselli e uova alla romana | secondo | steps_en: 4;richiesti5–8 | certo |
| f4000001-0000-0000-0000-000000000002 | Yogurt con banana e cacao | colazione | steps: 2;richiesti5–8 | certo |
| f4000001-0000-0000-0000-000000000002 | Yogurt con banana e cacao | colazione | steps_en: 2;richiesti5–8 | certo |
| f4000001-0000-0000-0000-000000000003 | Cornflakes con latte e mandorle | colazione | steps: 2;richiesti5–8 | certo |
| f4000001-0000-0000-0000-000000000003 | Cornflakes con latte e mandorle | colazione | steps_en: 2;richiesti5–8 | certo |
| f4000001-0000-0000-0000-000000000006 | Yogurt con pera e noci | colazione | steps: 2;richiesti5–8 | certo |
| f4000001-0000-0000-0000-000000000006 | Yogurt con pera e noci | colazione | steps_en: 2;richiesti5–8 | certo |
| f4000001-0000-0000-0000-000000000008 | Pane tostato con mandorle e banana | colazione | steps: 2;richiesti5–8 | certo |
| f4000001-0000-0000-0000-000000000008 | Pane tostato con mandorle e banana | colazione | steps_en: 2;richiesti5–8 | certo |
| f4000001-0000-0000-0000-000000000009 | Cornflakes con yogurt e kiwi | colazione | steps: 2;richiesti5–8 | certo |
| f4000001-0000-0000-0000-000000000009 | Cornflakes con yogurt e kiwi | colazione | steps_en: 2;richiesti5–8 | certo |
| f5000001-0000-0000-0000-000000000001 | Banana e cioccolato fondente | spuntino | steps: 1;richiesti5–8 | certo |
| f5000001-0000-0000-0000-000000000001 | Banana e cioccolato fondente | spuntino | steps_en: 1;richiesti5–8 | certo |
| f5000001-0000-0000-0000-000000000002 | Yogurt e noci | spuntino | steps: 1;richiesti5–8 | certo |
| f5000001-0000-0000-0000-000000000002 | Yogurt e noci | spuntino | steps_en: 1;richiesti5–8 | certo |
| f5000001-0000-0000-0000-000000000003 | Pera e cioccolato fondente | spuntino | steps: 1;richiesti5–8 | certo |
| f5000001-0000-0000-0000-000000000003 | Pera e cioccolato fondente | spuntino | steps_en: 1;richiesti5–8 | certo |
| f5000001-0000-0000-0000-000000000005 | Mela e cioccolato fondente | spuntino | steps: 1;richiesti5–8 | certo |
| f5000001-0000-0000-0000-000000000005 | Mela e cioccolato fondente | spuntino | steps_en: 1;richiesti5–8 | certo |
| f5000001-0000-0000-0000-000000000006 | Banana e noci | spuntino | steps: 1;richiesti5–8 | certo |
| f5000001-0000-0000-0000-000000000006 | Banana e noci | spuntino | steps_en: 1;richiesti5–8 | certo |
| f5000001-0000-0000-0000-000000000007 | Yogurt con banana e mandorle | spuntino | steps: 2;richiesti5–8 | certo |
| f5000001-0000-0000-0000-000000000007 | Yogurt con banana e mandorle | spuntino | steps_en: 2;richiesti5–8 | certo |
| f5000001-0000-0000-0000-000000000008 | Arancia e cioccolato fondente | spuntino | steps: 1;richiesti5–8 | certo |
| f5000001-0000-0000-0000-000000000008 | Arancia e cioccolato fondente | spuntino | steps_en: 1;richiesti5–8 | certo |
| f5000001-0000-0000-0000-000000000010 | Pera e yogurt | spuntino | steps: 2;richiesti5–8 | certo |
| f5000001-0000-0000-0000-000000000010 | Pera e yogurt | spuntino | steps_en: 2;richiesti5–8 | certo |
| f6000001-0000-0000-0000-000000000001 | Yogurt con cioccolato fondente e noci | dolce | steps: 2;richiesti5–8 | certo |
| f6000001-0000-0000-0000-000000000001 | Yogurt con cioccolato fondente e noci | dolce | steps_en: 2;richiesti5–8 | certo |
| f6000001-0000-0000-0000-000000000002 | Banana con cioccolato fondente fuso | dolce | steps: 3;richiesti5–8 | certo |
| f6000001-0000-0000-0000-000000000002 | Banana con cioccolato fondente fuso | dolce | steps_en: 3;richiesti5–8 | certo |
| f6000001-0000-0000-0000-000000000003 | Macedonia con mandorle | dolce | steps: 2;richiesti5–8 | certo |
| f6000001-0000-0000-0000-000000000003 | Macedonia con mandorle | dolce | steps_en: 2;richiesti5–8 | certo |
| f6000001-0000-0000-0000-000000000004 | Mele al forno con noci | dolce | steps: 3;richiesti5–8 | certo |
| f6000001-0000-0000-0000-000000000004 | Mele al forno con noci | dolce | steps_en: 3;richiesti5–8 | certo |
| f6000001-0000-0000-0000-000000000005 | Crema di ricotta e cacao | dolce | steps: 1;richiesti5–8 | certo |
| f6000001-0000-0000-0000-000000000005 | Crema di ricotta e cacao | dolce | steps_en: 1;richiesti5–8 | certo |
| f6000001-0000-0000-0000-000000000007 | Budino di banana | dolce | steps: 2;richiesti5–8 | certo |
| f6000001-0000-0000-0000-000000000007 | Budino di banana | dolce | steps_en: 2;richiesti5–8 | certo |
| f6000001-0000-0000-0000-000000000009 | Frittelle di banana | dolce | steps: 2;richiesti5–8 | certo |
| f6000001-0000-0000-0000-000000000009 | Frittelle di banana | dolce | steps_en: 2;richiesti5–8 | certo |
| f6000001-0000-0000-0000-000000000010 | Kiwi con miele e mandorle | dolce | steps: 2;richiesti5–8 | certo |
| f6000001-0000-0000-0000-000000000010 | Kiwi con miele e mandorle | dolce | steps_en: 2;richiesti5–8 | certo |
| f7126097-76f3-4155-a0f1-cc2faf3119b5 | Orzo perlato | contorno | steps: 3;richiesti5–8 | certo |
| f7126097-76f3-4155-a0f1-cc2faf3119b5 | Orzo perlato | contorno | steps_en: 3;richiesti5–8 | certo |
| f7eaa72a-08b3-4124-b0a6-11519288465a | Tacchino ai funghi | secondo | steps: 3;richiesti5–8 | certo |
| fd453211-c2cf-4ab4-bc0f-eda592f03d3f | Fave e piselli alla menta con aceto bianco | secondo | steps: 3;richiesti5–8 | certo |
| fdc0cd6b-53f1-4fb0-966f-8728c33fa23b | Frittata di spinaci e cipolla | secondo | steps: 2;richiesti5–8 | certo |
| fe51cad8-5beb-4cfc-8a69-12974154ddc7 | Uova e broccoli in padella | secondo | steps: 2;richiesti5–8 | certo |
| ff6d9cd1-4649-4f6b-9a8d-98174c1d69ef | Peperoni in padella | contorno | steps: 2;richiesti5–8 | certo |
| ffaeafc7-a2fa-4d78-8ca9-93c8ec7a4c1a | Merluzzo e pomodorini in padella | secondo | steps: 3;richiesti5–8 | certo |

## passi_generici

| dish_id | Piatto | Slot | Motivo | Certezza |
| --- | --- | --- | --- | --- |
| 032c3a28-343c-40d6-b89b-a96eb0ba45b3 | Orata e zucchine in padella | secondo | steps:passi candidati generici [1, 2] | da controllare |
| 032c3a28-343c-40d6-b89b-a96eb0ba45b3 | Orata e zucchine in padella | secondo | steps_en:passi candidati generici [4] | da controllare |
| 04cf1610-3f4d-4dae-8ab1-aefffb9a8486 | Tacchino alla pizzaiola | secondo | steps:passi candidati generici [1, 2] | da controllare |
| 066def34-6d5d-473c-a4a7-b5c65c6b1d4f | Sarde in padella con finocchietto | secondo | steps:passi candidati generici [1, 2, 3] | da controllare |
| 072c19c7-f72b-4d60-ac47-3378c2ff9ed8 | Pollo e funghi in padella | secondo | steps:passi candidati generici [2, 3] | da controllare |
| 09624782-535f-445a-836c-a34338a2b427 | Pasta integrale | contorno | steps:passi candidati generici [1] | da controllare |
| 0a141969-42b0-4997-9d3d-ed96e0f9252d | Tacchino e melanzane in padella | secondo | steps:passi candidati generici [1, 2, 3] | da controllare |
| 0bfe0d19-e5c6-4eef-8bfe-7fbea4f9d7d4 | Orata al forno con finocchi | secondo | steps:passi candidati generici [1, 2] | da controllare |
| 0bfe0d19-e5c6-4eef-8bfe-7fbea4f9d7d4 | Orata al forno con finocchi | secondo | steps_en:passi candidati generici [1] | da controllare |
| 0ef5df81-a692-4f0c-b2b2-b4976236c57f | Sardine e finocchi in padella | secondo | steps:passi candidati generici [1, 2, 3] | da controllare |
| 1376803e-3490-44de-a3be-6b05360ff0ce | Merluzzo e finocchi in padella | secondo | steps:passi candidati generici [1, 2, 3] | da controllare |
| 15aaf1a1-f640-49d1-8978-a3c4879d55fb | Pollo e zucchine alla griglia | secondo | steps:passi candidati generici [2] | da controllare |
| 1927a7c6-1b30-4d74-bde0-cd29d2800d50 | Sgombro in agrodolce | secondo | steps:passi candidati generici [1] | da controllare |
| 19b48973-4dac-4d7a-afd4-093ceb98cb1c | Melanzane al forno con mozzarella | secondo | steps:passi candidati generici [1, 2] | da controllare |
| 1c286654-4cf5-4781-b115-bb12687bf91a | Insalata di rucola e pomodorini | contorno | steps:passi candidati generici [1, 2] | da controllare |
| 1c6cc988-b2a1-44f3-8786-de630e7e34cc | Crema di riso con frutta | colazione | steps:passi candidati generici [1, 3] | da controllare |
| 1c6cc988-b2a1-44f3-8786-de630e7e34cc | Crema di riso con frutta | colazione | steps_en:passi candidati generici [1, 3] | da controllare |
| 1c7fce71-8b53-4e58-83aa-3ac4d12e7317 | Lenticchie in umido veloci | secondo | steps:passi candidati generici [1, 2, 3] | da controllare |
| 1ea88888-90e2-4b78-9e89-6c7982e21a4e | Pane di segale | contorno | steps_en:passi candidati generici [1] | da controllare |
| 22222222-0001-0002-0001-000000000002 | Merluzzo con due contorni | secondo | steps:passi candidati generici [1] | da controllare |
| 223fd071-939b-407c-b153-cfa246edd72b | Pollo e pomodori in padella | secondo | steps:passi candidati generici [1, 2] | da controllare |
| 25cf34b5-2e46-443f-86ca-0fe618f9e463 | Cicoria ripassata | contorno | steps:passi candidati generici [1] | da controllare |
| 2738af3f-62ed-46fa-930f-885b985d2a0c | Uova in purgatorio | secondo | steps:passi candidati generici [1, 4] | da controllare |
| 290dd7e9-353e-4a51-b9de-03d03c9cb299 | Carote al limone e prezzemolo | contorno | steps:passi candidati generici [1, 2] | da controllare |
| 2945e33c-a52f-42e4-b11a-846aa53a46c3 | Insalata di uova e verdure | secondo | steps:passi candidati generici [1, 2, 3] | da controllare |
| 2945e33c-a52f-42e4-b11a-846aa53a46c3 | Insalata di uova e verdure | secondo | steps_en:passi candidati generici [5] | da controllare |
| 2aaba05e-e850-41f3-a9ab-c1c2fb959ad4 | Spinaci al limone | contorno | steps:passi candidati generici [1, 2] | da controllare |
| 2b32550a-6d31-497f-a92c-89138f66f491 | Fagioli e cavolo riccio in padella | secondo | steps:passi candidati generici [1, 2] | da controllare |
| 2bff380e-430e-4315-b04e-39cef7d60997 | Insalata di tonno e fagioli | secondo | steps:passi candidati generici [1, 2, 3] | da controllare |
| 2d0adf98-0670-486e-985d-ddc3b11bc6b9 | Farro perlato | contorno | steps:passi candidati generici [1] | da controllare |
| 2d0adf98-0670-486e-985d-ddc3b11bc6b9 | Farro perlato | contorno | steps_en:passi candidati generici [1] | da controllare |
| 2f64e569-94d4-42b6-bdfc-731bd6c9dae6 | Branzino all'acqua pazza | secondo | steps:passi candidati generici [1] | da controllare |
| 310c3710-c4ed-44eb-930d-e9de7413d218 | Pane integrale | contorno | steps:passi candidati generici [1] | da controllare |
| 310c3710-c4ed-44eb-930d-e9de7413d218 | Pane integrale | contorno | steps_en:passi candidati generici [1] | da controllare |
| 321c9301-ed8a-4417-81c3-1aa7a3bc3601 | Frittata di cavolfiore | secondo | steps_en:passi candidati generici [1] | da controllare |
| 32835875-5e29-4af0-a225-955bbb142e0c | Carciofi in padella | contorno | steps:passi candidati generici [1, 2] | da controllare |
| 3297b9b6-da87-4a73-927d-b88107d232af | Fettine di maiale in padella con salvia | secondo | steps:passi candidati generici [5] | da controllare |
| 3297b9b6-da87-4a73-927d-b88107d232af | Fettine di maiale in padella con salvia | secondo | steps_en:passi candidati generici [5] | da controllare |
| 33333333-0001-0002-0001-000000000002 | Fagioli con verdure | secondo | steps_en:passi candidati generici [8] | da controllare |
| 33713408-da18-409f-a88a-af40a256efba | Melanzane a funghetto | contorno | steps:passi candidati generici [1, 2] | da controllare |
| 33a16ffd-8333-4672-90e4-75718b384269 | Merluzzo con cavolo riccio | secondo | steps:passi candidati generici [1, 3] | da controllare |
| 33fd4b58-0cb4-4695-a423-657371896880 | Orata al forno con pomodorini | secondo | steps:passi candidati generici [1, 2, 3] | da controllare |
| 33fd4b58-0cb4-4695-a423-657371896880 | Orata al forno con pomodorini | secondo | steps_en:passi candidati generici [1] | da controllare |
| 3831a467-9568-4f68-9a3d-0dd610a80ab3 | Pane integrale | contorno | steps:passi candidati generici [1, 2, 3] | da controllare |
| 3831a467-9568-4f68-9a3d-0dd610a80ab3 | Pane integrale | contorno | steps_en:passi candidati generici [1] | da controllare |
| 3b9de306-bf43-4412-8c2a-99252ad9125f | Cipolle al forno | contorno | steps:passi candidati generici [1, 2] | da controllare |
| 3b9de306-bf43-4412-8c2a-99252ad9125f | Cipolle al forno | contorno | steps_en:passi candidati generici [1] | da controllare |
| 3cd21c4e-760a-423d-b81d-1fd9704bbec5 | Sardine e pomodori in padella | secondo | steps:passi candidati generici [1, 2, 3] | da controllare |
| 40cc7014-35fb-4703-8e72-dd0a67d7488e | Pane | contorno | steps:passi candidati generici [1] | da controllare |
| 40cc7014-35fb-4703-8e72-dd0a67d7488e | Pane | contorno | steps_en:passi candidati generici [1] | da controllare |
| 45754750-9c4f-4d16-a590-460258cbb5a5 | Insalata di lenticchie con sedano e carote | secondo | steps:passi candidati generici [1] | da controllare |
| 45754750-9c4f-4d16-a590-460258cbb5a5 | Insalata di lenticchie con sedano e carote | secondo | steps_en:passi candidati generici [1] | da controllare |
| 46c211d5-aabf-4b97-a428-453441e8337c | Salmone e cavolo verza | secondo | steps:passi candidati generici [1, 2] | da controllare |
| 46fc23bb-330b-41aa-ac62-65ebca6f01a7 | Sgombro e rucola | secondo | steps:passi candidati generici [2] | da controllare |
| 48c9f7e6-654b-45a7-bff2-3ee7d5bd9eaf | Vitello ai funghi | secondo | steps:passi candidati generici [2, 3] | da controllare |
| 48c9f7e6-654b-45a7-bff2-3ee7d5bd9eaf | Vitello ai funghi | secondo | steps_en:passi candidati generici [3] | da controllare |
| 49049b50-9e12-4f3f-96be-40144163943b | Salmone alla piastra con rucola | secondo | steps:passi candidati generici [3] | da controllare |
| 4d4581d4-1903-453a-a460-941ba99f4b3b | Uova e peperoni in padella | secondo | steps:passi candidati generici [1, 3] | da controllare |
| 4d8e9437-84b1-4022-8b7e-9820ed3a95c9 | Verza stufata | contorno | steps:passi candidati generici [1, 2] | da controllare |
| 4de053b4-3d63-4c45-89e0-9cc193bb1b28 | Patate e fagiolini lessi | contorno | steps:passi candidati generici [2, 3] | da controllare |
| 4de053b4-3d63-4c45-89e0-9cc193bb1b28 | Patate e fagiolini lessi | contorno | steps_en:passi candidati generici [2, 3] | da controllare |
| 53299885-d661-410b-836f-615f4ab3891d | Branzino e zucchine in padella | secondo | steps:passi candidati generici [1, 2, 3] | da controllare |
| 53a4eb0d-3695-48fd-97c9-c92f640f64c7 | Insalata tiepida di borlotti con cipolla rossa | secondo | steps:passi candidati generici [1] | da controllare |
| 53a4eb0d-3695-48fd-97c9-c92f640f64c7 | Insalata tiepida di borlotti con cipolla rossa | secondo | steps_en:passi candidati generici [1] | da controllare |
| 53ac22fe-96b3-4b5e-b628-20c67cb77d4d | Peperonata con uova | secondo | steps:passi candidati generici [1, 2] | da controllare |
| 53fa0f8f-8079-4ba0-b64a-9ba3aa3f18d9 | Petto di tacchino al timo | secondo | steps:passi candidati generici [1, 2, 3, 4] | da controllare |
| 53fafcd9-8d17-425c-95f8-e3c09a04cd8a | Uova e cavolo verza | secondo | steps:passi candidati generici [1, 2] | da controllare |
| 5838689e-bf1d-4cee-a001-ceabaf80d6f1 | Patate al forno al rosmarino | contorno | steps:passi candidati generici [2] | da controllare |
| 5838689e-bf1d-4cee-a001-ceabaf80d6f1 | Patate al forno al rosmarino | contorno | steps_en:passi candidati generici [2] | da controllare |
| 5a7b2d90-c4b0-4c1e-85e1-8676c9412e37 | Insalata di ceci e verdure | secondo | steps:passi candidati generici [1, 2, 3] | da controllare |
| 5a7b2d90-c4b0-4c1e-85e1-8676c9412e37 | Insalata di ceci e verdure | secondo | steps_en:passi candidati generici [1] | da controllare |
| 5ec9b0d2-d57e-4ab7-8c95-6fd94bd0541f | Merluzzo e broccoli al forno | secondo | steps:passi candidati generici [1, 2] | da controllare |
| 5ec9b0d2-d57e-4ab7-8c95-6fd94bd0541f | Merluzzo e broccoli al forno | secondo | steps_en:passi candidati generici [1] | da controllare |
| 5f5092c7-e4e5-4cea-865d-6884ad3a6af8 | Lenticchie saltate con pomodorini e aglio | secondo | steps:passi candidati generici [1, 5] | da controllare |
| 5f5092c7-e4e5-4cea-865d-6884ad3a6af8 | Lenticchie saltate con pomodorini e aglio | secondo | steps_en:passi candidati generici [1, 5] | da controllare |
| 5fc9770b-ffc8-4ce7-b162-afbac08ead7e | Fagiolini all'agro | contorno | steps:passi candidati generici [1, 2] | da controllare |
| 64be79c2-797d-45be-b728-cc9896e46c73 | Pane carasau | contorno | steps:passi candidati generici [1] | da controllare |
| 64be79c2-797d-45be-b728-cc9896e46c73 | Pane carasau | contorno | steps_en:passi candidati generici [1] | da controllare |
| 652bc760-3ee0-4fef-9a3d-68f554861ca3 | Zucca al forno con rosmarino | contorno | steps:passi candidati generici [1, 2] | da controllare |
| 652bc760-3ee0-4fef-9a3d-68f554861ca3 | Zucca al forno con rosmarino | contorno | steps_en:passi candidati generici [1] | da controllare |
| 6532246c-6d12-45d7-921c-60be6975a4a8 | Coniglio alle erbe | secondo | steps:passi candidati generici [1, 2] | da controllare |
| 65e3b8ed-d956-4944-bdc7-f5d98051d2a2 | Riso integrale | contorno | steps:passi candidati generici [1] | da controllare |
| 65e3b8ed-d956-4944-bdc7-f5d98051d2a2 | Riso integrale | contorno | steps_en:passi candidati generici [5] | da controllare |
| 660082a3-b74c-4501-a8ac-0a58386fb18f | Tofu in padella con zucchine | secondo | steps:passi candidati generici [6] | da controllare |
| 660082a3-b74c-4501-a8ac-0a58386fb18f | Tofu in padella con zucchine | secondo | steps_en:passi candidati generici [5, 6] | da controllare |
| 6897442b-0df6-439a-93d2-fffcc45850ce | Patate in tegame al pomodoro | contorno | steps:passi candidati generici [1, 3] | da controllare |
| 6897442b-0df6-439a-93d2-fffcc45850ce | Patate in tegame al pomodoro | contorno | steps_en:passi candidati generici [1, 3] | da controllare |
| 69f80bbd-ae77-4348-822c-310bd9285ca9 | Gamberi aglio e prezzemolo | secondo | steps:passi candidati generici [1, 4] | da controllare |
| 6e54ba5c-88d9-49a5-b84a-a7b06f2bac09 | Polpette di lenticchie al forno con farina di ceci | secondo | steps:passi candidati generici [1, 2] | da controllare |
| 6e54ba5c-88d9-49a5-b84a-a7b06f2bac09 | Polpette di lenticchie al forno con farina di ceci | secondo | steps_en:passi candidati generici [1, 2] | da controllare |
| 717cdd9a-654b-4e7f-a7bc-74215dd84f3f | Finocchi gratinati al forno | contorno | steps:passi candidati generici [2, 3] | da controllare |
| 717cdd9a-654b-4e7f-a7bc-74215dd84f3f | Finocchi gratinati al forno | contorno | steps_en:passi candidati generici [3] | da controllare |
| 73c7002a-06e5-4b00-851c-896758095572 | Vitello al limone | secondo | steps:passi candidati generici [1, 2, 3] | da controllare |
| 73c7002a-06e5-4b00-851c-896758095572 | Vitello al limone | secondo | steps_en:passi candidati generici [4] | da controllare |
| 74cc6128-5d99-425e-9bc6-2c919686ffac | Pollo e peperoni in padella | secondo | steps:passi candidati generici [1, 2] | da controllare |
| 756dfc24-796e-43d0-afe2-f6258bae08c1 | Zucca in umido con pomodoro e salvia | contorno | steps:passi candidati generici [1] | da controllare |
| 756dfc24-796e-43d0-afe2-f6258bae08c1 | Zucca in umido con pomodoro e salvia | contorno | steps_en:passi candidati generici [1] | da controllare |
| 79e3717f-7c58-4b0b-ab72-9da12a5b3e9a | Pollo alla cacciatora | secondo | steps:passi candidati generici [1, 2, 3] | da controllare |
| 7a7fdbe0-9e8e-4d6d-88de-e27a69d5b686 | Ceci e spinaci in padella | secondo | steps:passi candidati generici [1, 3] | da controllare |
| 7accdf5b-94f6-4a02-aa00-479e294d0704 | Seppie in umido | secondo | steps:passi candidati generici [1, 2] | da controllare |
| 7b13a60b-59b2-49ba-8abe-dd5c6444b399 | Tonno e fagioli con rucola | secondo | steps:passi candidati generici [1, 2, 3] | da controllare |
| 7c2eee64-043b-459d-bdaa-85f6e4da55e5 | Tacchino e verza in padella | secondo | steps:passi candidati generici [1, 2] | da controllare |
| 7dfa226d-40fc-42c8-9714-09b45641a0bf | Fettine di tacchino ai ferri | secondo | steps:passi candidati generici [5] | da controllare |
| 7dfa226d-40fc-42c8-9714-09b45641a0bf | Fettine di tacchino ai ferri | secondo | steps_en:passi candidati generici [5] | da controllare |
| 7ec6212f-a46a-4361-a375-4cf5fab03e67 | Ceci arrostiti al timo con zucca e balsamico | secondo | steps_en:passi candidati generici [1] | da controllare |
| 80a59d9d-562c-4d32-b939-4432b02393ea | Yogurt di soia con frutta e semi | colazione | steps_en:passi candidati generici [2] | da controllare |
| 82196ad1-441e-451d-9326-e2603423016f | Tacchino e carciofi in padella | secondo | steps:passi candidati generici [1, 2, 3] | da controllare |
| 874c343d-ca14-4d9e-bdd9-c95f002c7666 | Merluzzo al cartoccio con pomodorini e olive | secondo | steps:passi candidati generici [3] | da controllare |
| 874c343d-ca14-4d9e-bdd9-c95f002c7666 | Merluzzo al cartoccio con pomodorini e olive | secondo | steps_en:passi candidati generici [3] | da controllare |
| 878be54a-1e56-4a00-bc43-cc1691ae550c | Pane senza glutine tostato con marmellata | colazione | steps:passi candidati generici [1, 2] | da controllare |
| 878be54a-1e56-4a00-bc43-cc1691ae550c | Pane senza glutine tostato con marmellata | colazione | steps_en:passi candidati generici [1, 2] | da controllare |
| 8aff5843-2bf3-4f78-acc3-49d05945d35d | Spinaci e uova in padella | secondo | steps:passi candidati generici [1, 3] | da controllare |
| 8bb74269-17fc-4e3a-9676-0944eefdfdf3 | Sgombro e patate al forno | secondo | steps:passi candidati generici [1, 2, 3] | da controllare |
| 8bb74269-17fc-4e3a-9676-0944eefdfdf3 | Sgombro e patate al forno | secondo | steps_en:passi candidati generici [1] | da controllare |
| 8d57b79e-34d4-40e6-80a3-581f86bc4dac | Pollo alle erbe con broccoli | secondo | steps:passi candidati generici [1, 2, 3] | da controllare |
| 950107bb-00a2-4b6b-9983-b01e4f8c779e | Pane senza glutine | contorno | steps_en:passi candidati generici [1] | da controllare |
| 95167b59-8550-4b85-95b9-0b3d34a437ea | Pollo alla griglia con rosmarino | secondo | steps:passi candidati generici [3] | da controllare |
| 9560b1b7-e1d6-40f2-9331-788dee9b6208 | Gallette di riso | contorno | steps:passi candidati generici [1] | da controllare |
| 9560b1b7-e1d6-40f2-9331-788dee9b6208 | Gallette di riso | contorno | steps_en:passi candidati generici [1] | da controllare |
| 96bbdb2f-9380-41ca-b8a3-252208449af7 | Maiale al finocchio in padella | secondo | steps:passi candidati generici [2] | da controllare |
| 9c2d00ff-af93-414c-9cc5-47e5715db659 | Gamberi e pomodorini in padella | secondo | steps:passi candidati generici [1, 2] | da controllare |
| 9fd0677e-228e-4b27-a33a-f96c4247cae6 | Patate in padella | contorno | steps:passi candidati generici [1] | da controllare |
| 9fd0677e-228e-4b27-a33a-f96c4247cae6 | Patate in padella | contorno | steps_en:passi candidati generici [1] | da controllare |
| 9ffec7b2-e67d-4434-91d5-83b7b8506431 | Orata e verdure al forno | secondo | steps:passi candidati generici [1, 2, 3] | da controllare |
| 9ffec7b2-e67d-4434-91d5-83b7b8506431 | Orata e verdure al forno | secondo | steps_en:passi candidati generici [1] | da controllare |
| a070a043-a86b-4f04-a723-19f3e89cf47b | Merluzzo in padella al limone | secondo | steps:passi candidati generici [1] | da controllare |
| a1900001-0000-0000-0000-000000000002 | Orzo con funghi e piselli | primo | steps:passi candidati generici [3] | da controllare |
| a1900001-0000-0000-0000-000000000002 | Orzo con funghi e piselli | primo | steps_en:passi candidati generici [3] | da controllare |
| a1900001-0000-0000-0000-000000000005 | Farro con radicchio e noci | primo | steps:passi candidati generici [1, 3] | da controllare |
| a1900001-0000-0000-0000-000000000005 | Farro con radicchio e noci | primo | steps_en:passi candidati generici [1, 3] | da controllare |
| a1900001-0000-0000-0000-000000000007 | Riso con finocchi e arancia | primo | steps:passi candidati generici [1] | da controllare |
| a1900001-0000-0000-0000-000000000007 | Riso con finocchi e arancia | primo | steps_en:passi candidati generici [1] | da controllare |
| a1900001-0000-0000-0000-000000000008 | Orzo con pomodorini e rucola | primo | steps:passi candidati generici [1] | da controllare |
| a1900001-0000-0000-0000-000000000008 | Orzo con pomodorini e rucola | primo | steps_en:passi candidati generici [1] | da controllare |
| a1900001-0000-0000-0000-000000000009 | Pasta con polpo e pomodoro | primo | steps:passi candidati generici [2, 3] | da controllare |
| a1900001-0000-0000-0000-000000000009 | Pasta con polpo e pomodoro | primo | steps_en:passi candidati generici [2, 3] | da controllare |
| a1900001-0000-0000-0000-000000000011 | Riso con cavoletti | primo | steps:passi candidati generici [2, 3] | da controllare |
| a1900001-0000-0000-0000-000000000011 | Riso con cavoletti | primo | steps_en:passi candidati generici [2, 3] | da controllare |
| a1900001-0000-0000-0000-000000000013 | Farro con sedano e carote | primo | steps:passi candidati generici [1, 3] | da controllare |
| a1900001-0000-0000-0000-000000000013 | Farro con sedano e carote | primo | steps_en:passi candidati generici [1, 3] | da controllare |
| a27106fb-e60f-44c7-86f8-faa8ac121ce4 | Gallette di riso al sesamo | contorno | steps_en:passi candidati generici [1] | da controllare |
| a2900001-0000-0000-0000-000000000003 | Seppie con piselli | secondo | steps:passi candidati generici [1] | da controllare |
| a2900001-0000-0000-0000-000000000012 | Pecorino con fave | secondo | steps:passi candidati generici [2, 3] | da controllare |
| a2900001-0000-0000-0000-000000000012 | Pecorino con fave | secondo | steps_en:passi candidati generici [2, 3] | da controllare |
| a2900001-0000-0000-0000-000000000013 | Trota con finocchi | secondo | steps:passi candidati generici [2] | da controllare |
| a2977fa2-197b-49e1-a2db-47544245a32d | Scaloppine al limone | secondo | steps:passi candidati generici [1, 2, 3] | da controllare |
| a2977fa2-197b-49e1-a2db-47544245a32d | Scaloppine al limone | secondo | steps_en:passi candidati generici [4] | da controllare |
| a3485427-647e-46dc-97b4-2e0df4960bf1 | Frittata ai funghi | secondo | steps:passi candidati generici [6] | da controllare |
| a3485427-647e-46dc-97b4-2e0df4960bf1 | Frittata ai funghi | secondo | steps_en:passi candidati generici [6] | da controllare |
| a3900001-0000-0000-0000-000000000001 | Cavoletti saltati | contorno | steps_en:passi candidati generici [1] | da controllare |
| a3900001-0000-0000-0000-000000000002 | Porri stufati | contorno | steps_en:passi candidati generici [1] | da controllare |
| a3900001-0000-0000-0000-000000000003 | Sedano e carote | contorno | steps_en:passi candidati generici [1] | da controllare |
| a3900001-0000-0000-0000-000000000004 | Finocchi al forno | contorno | steps_en:passi candidati generici [1] | da controllare |
| a3900001-0000-0000-0000-000000000005 | Rucola e pomodorini | contorno | steps_en:passi candidati generici [1] | da controllare |
| a3900001-0000-0000-0000-000000000006 | Radicchio grigliato | contorno | steps_en:passi candidati generici [1] | da controllare |
| a3900001-0000-0000-0000-000000000007 | Cetrioli in insalata | contorno | steps_en:passi candidati generici [1] | da controllare |
| a3900001-0000-0000-0000-000000000008 | Insalata di finocchi e arance | contorno | steps_en:passi candidati generici [1] | da controllare |
| a3900001-0000-0000-0000-000000000009 | Zucchine e menta | contorno | steps_en:passi candidati generici [1] | da controllare |
| a3900001-0000-0000-0000-000000000011 | Cavolo e mele | contorno | steps_en:passi candidati generici [1] | da controllare |
| a3900001-0000-0000-0000-000000000012 | Peperoni e cipolle | contorno | steps_en:passi candidati generici [1] | da controllare |
| a3900001-0000-0000-0000-000000000013 | Broccoli e mandorle | contorno | steps_en:passi candidati generici [1] | da controllare |
| a3ff8f9c-c434-410b-83aa-e41490f5acfa | Branzino e finocchi al forno | secondo | steps:passi candidati generici [1, 2] | da controllare |
| a3ff8f9c-c434-410b-83aa-e41490f5acfa | Branzino e finocchi al forno | secondo | steps_en:passi candidati generici [1] | da controllare |
| a6b6b3b3-f7a1-49fe-9f46-7b90cda5eb9b | Hamburger di manzo in padella | secondo | steps:passi candidati generici [4] | da controllare |
| a6b6b3b3-f7a1-49fe-9f46-7b90cda5eb9b | Hamburger di manzo in padella | secondo | steps_en:passi candidati generici [4] | da controllare |
| a72417f4-86e3-45c9-871d-fdd5d9e22aa2 | Tonno fresco alla siciliana | secondo | steps:passi candidati generici [2] | da controllare |
| a84fc16e-cfe9-42b7-9758-433bc86b8945 | Involtini di tacchino leggeri | secondo | steps:passi candidati generici [1, 2] | da controllare |
| a9488b47-aeb1-4985-a084-fb4eb8247c14 | Insalata di finocchi | contorno | steps:passi candidati generici [1, 2] | da controllare |
| ab40e566-ce8f-4332-a8c8-4a7014b79254 | Tonno fresco e pomodorini | secondo | steps:passi candidati generici [2] | da controllare |
| ad2810df-f481-42e1-96d6-511df9c18416 | Verza e fagioli in umido | secondo | steps:passi candidati generici [1] | da controllare |
| ad2810df-f481-42e1-96d6-511df9c18416 | Verza e fagioli in umido | secondo | steps_en:passi candidati generici [1] | da controllare |
| ae6cec5d-7cab-4030-b956-cdd0bc49e8c4 | Patate schiacciate all'olio e prezzemolo | contorno | steps:passi candidati generici [1, 2, 3] | da controllare |
| ae6cec5d-7cab-4030-b956-cdd0bc49e8c4 | Patate schiacciate all'olio e prezzemolo | contorno | steps_en:passi candidati generici [1, 2, 3] | da controllare |
| b1a00001-0000-0000-0000-000000000001 | Miglio con verdure | primo | steps:passi candidati generici [2, 3] | da controllare |
| b1a00001-0000-0000-0000-000000000001 | Miglio con verdure | primo | steps_en:passi candidati generici [2, 3] | da controllare |
| b1a00001-0000-0000-0000-000000000002 | Grano saraceno con funghi | primo | steps:passi candidati generici [3] | da controllare |
| b1a00001-0000-0000-0000-000000000002 | Grano saraceno con funghi | primo | steps_en:passi candidati generici [1, 3] | da controllare |
| b1a00001-0000-0000-0000-000000000003 | Couscous con verdure miste | primo | steps:passi candidati generici [2, 3] | da controllare |
| b1a00001-0000-0000-0000-000000000003 | Couscous con verdure miste | primo | steps_en:passi candidati generici [2, 3] | da controllare |
| b1a00001-0000-0000-0000-000000000004 | Pasta integrale con broccoli | primo | steps:passi candidati generici [1] | da controllare |
| b1a00001-0000-0000-0000-000000000004 | Pasta integrale con broccoli | primo | steps_en:passi candidati generici [1] | da controllare |
| b1a00001-0000-0000-0000-000000000006 | Riso basmati con verdure | primo | steps:passi candidati generici [1, 2, 3] | da controllare |
| b1a00001-0000-0000-0000-000000000006 | Riso basmati con verdure | primo | steps_en:passi candidati generici [1, 2, 3] | da controllare |
| b1a00001-0000-0000-0000-000000000007 | Farro perlato con pomodoro | primo | steps:passi candidati generici [2] | da controllare |
| b1a00001-0000-0000-0000-000000000007 | Farro perlato con pomodoro | primo | steps_en:passi candidati generici [2] | da controllare |
| b1a00001-0000-0000-0000-000000000008 | Pasta integrale con melanzane | primo | steps:passi candidati generici [1, 2] | da controllare |
| b1a00001-0000-0000-0000-000000000008 | Pasta integrale con melanzane | primo | steps_en:passi candidati generici [1] | da controllare |
| b1a00001-0000-0000-0000-000000000009 | Couscous con ceci | primo | steps:passi candidati generici [1] | da controllare |
| b1a00001-0000-0000-0000-000000000009 | Couscous con ceci | primo | steps_en:passi candidati generici [1] | da controllare |
| b1a00001-0000-0000-0000-000000000010 | Grano saraceno con zucca | primo | steps:passi candidati generici [1, 3] | da controllare |
| b1a00001-0000-0000-0000-000000000010 | Grano saraceno con zucca | primo | steps_en:passi candidati generici [1, 2, 3] | da controllare |
| b1a00001-0000-0000-0000-000000000012 | Miglio con cavolo verza | primo | steps:passi candidati generici [1, 2, 3] | da controllare |
| b1a00001-0000-0000-0000-000000000012 | Miglio con cavolo verza | primo | steps_en:passi candidati generici [1, 2, 3] | da controllare |
| b1a00001-0000-0000-0000-000000000015 | Farro con barbabietole | primo | steps:passi candidati generici [1, 2] | da controllare |
| b1a00001-0000-0000-0000-000000000015 | Farro con barbabietole | primo | steps_en:passi candidati generici [1] | da controllare |
| b1a00001-0000-0000-0000-000000000016 | Orzo con rape | primo | steps:passi candidati generici [1] | da controllare |
| b1a00001-0000-0000-0000-000000000016 | Orzo con rape | primo | steps_en:passi candidati generici [1] | da controllare |
| b1a00001-0000-0000-0000-000000000017 | Couscous con verdure e mandorle | primo | steps:passi candidati generici [1, 2] | da controllare |
| b1a00001-0000-0000-0000-000000000017 | Couscous con verdure e mandorle | primo | steps_en:passi candidati generici [1, 2] | da controllare |
| b1a00001-0000-0000-0000-000000000018 | Grano saraceno con carciofi | primo | steps:passi candidati generici [1, 2, 3] | da controllare |
| b1a00001-0000-0000-0000-000000000018 | Grano saraceno con carciofi | primo | steps_en:passi candidati generici [1, 2, 3] | da controllare |
| b2a00001-0000-0000-0000-000000000001 | Branzino al forno con limone | secondo | steps:passi candidati generici [2] | da controllare |
| b2a00001-0000-0000-0000-000000000001 | Branzino al forno con limone | secondo | steps_en:passi candidati generici [1] | da controllare |
| b2a00001-0000-0000-0000-000000000006 | Lonza di maiale con verdure | secondo | steps:passi candidati generici [1, 2] | da controllare |
| b2a00001-0000-0000-0000-000000000007 | Vitello con funghi | secondo | steps:passi candidati generici [1, 2] | da controllare |
| b2a00001-0000-0000-0000-000000000007 | Vitello con funghi | secondo | steps_en:passi candidati generici [7] | da controllare |
| b2a00001-0000-0000-0000-000000000008 | Pollo coscia al forno con patate | secondo | steps:passi candidati generici [2] | da controllare |
| b2a00001-0000-0000-0000-000000000008 | Pollo coscia al forno con patate | secondo | steps_en:passi candidati generici [1] | da controllare |
| b2a00001-0000-0000-0000-000000000014 | Branzino con carciofi | secondo | steps_en:passi candidati generici [3, 8] | da controllare |
| b2a00001-0000-0000-0000-000000000015 | Sgombro con finocchi | secondo | steps_en:passi candidati generici [3] | da controllare |
| b2a00001-0000-0000-0000-000000000016 | Pollo coscia con cavolo verza | secondo | steps:passi candidati generici [1] | da controllare |
| b2a00001-0000-0000-0000-000000000016 | Pollo coscia con cavolo verza | secondo | steps_en:passi candidati generici [1] | da controllare |
| b3a00001-0000-0000-0000-000000000001 | Cavolo verza saltato | contorno | steps_en:passi candidati generici [1] | da controllare |
| b3a00001-0000-0000-0000-000000000002 | Barbabietole in insalata | contorno | steps_en:passi candidati generici [1] | da controllare |
| b3a00001-0000-0000-0000-000000000003 | Rape saltate | contorno | steps_en:passi candidati generici [1] | da controllare |
| b3a00001-0000-0000-0000-000000000004 | Scarola ripassata | contorno | steps_en:passi candidati generici [1] | da controllare |
| b3a00001-0000-0000-0000-000000000005 | Bieta saltata | contorno | steps_en:passi candidati generici [1] | da controllare |
| b3a00001-0000-0000-0000-000000000006 | Zucca al forno con rosmarino | contorno | steps_en:passi candidati generici [1] | da controllare |
| b3a00001-0000-0000-0000-000000000007 | Insalata di barbabietole e rucola | contorno | steps_en:passi candidati generici [1] | da controllare |
| b3a00001-0000-0000-0000-000000000008 | Verdure miste al vapore | contorno | steps_en:passi candidati generici [1] | da controllare |
| b3a00001-0000-0000-0000-000000000009 | Insalata di scarola e finocchi | contorno | steps_en:passi candidati generici [1] | da controllare |
| b3a00001-0000-0000-0000-000000000010 | Bieta e patate | contorno | steps_en:passi candidati generici [1] | da controllare |
| b3a00001-0000-0000-0000-000000000011 | Cavolo verza e carote | contorno | steps_en:passi candidati generici [1] | da controllare |
| b3a00001-0000-0000-0000-000000000012 | Rape e finocchi | contorno | steps_en:passi candidati generici [1] | da controllare |
| b5ba0c0b-9fd0-4405-8fbe-2891ae05cc17 | Cavolo nero saltato | contorno | steps:passi candidati generici [1, 2] | da controllare |
| b5ba0c0b-9fd0-4405-8fbe-2891ae05cc17 | Cavolo nero saltato | contorno | steps_en:passi candidati generici [5] | da controllare |
| b6a00001-0000-0000-0000-000000000001 | Composta di prugne | dolce | steps:passi candidati generici [1, 5] | da controllare |
| b6a00001-0000-0000-0000-000000000001 | Composta di prugne | dolce | steps_en:passi candidati generici [1] | da controllare |
| b6a00001-0000-0000-0000-000000000002 | Pesche con zucchero | dolce | steps:passi candidati generici [1, 3] | da controllare |
| b6a00001-0000-0000-0000-000000000002 | Pesche con zucchero | dolce | steps_en:passi candidati generici [1, 3] | da controllare |
| b6a00001-0000-0000-0000-000000000004 | Yogurt con composta di prugne | dolce | steps:passi candidati generici [1, 7] | da controllare |
| b6a00001-0000-0000-0000-000000000004 | Yogurt con composta di prugne | dolce | steps_en:passi candidati generici [1, 7] | da controllare |
| b6a00001-0000-0000-0000-000000000005 | Macedonia con pesche e albicocche | dolce | steps:passi candidati generici [1, 2, 5, 6] | da controllare |
| b6a00001-0000-0000-0000-000000000005 | Macedonia con pesche e albicocche | dolce | steps_en:passi candidati generici [1, 2, 5, 6] | da controllare |
| b6d7fce8-3d7b-4c07-b88a-bb6bf3eaa8a3 | Pollo e broccoli al forno | secondo | steps:passi candidati generici [1, 2] | da controllare |
| b6d7fce8-3d7b-4c07-b88a-bb6bf3eaa8a3 | Pollo e broccoli al forno | secondo | steps_en:passi candidati generici [1, 5] | da controllare |
| b7e7d64c-3767-4ea1-8435-db3a760d2e14 | Salmone e finocchi in padella | secondo | steps:passi candidati generici [1, 3] | da controllare |
| b80d2db0-0ddd-48d4-8fa5-a702efeee666 | Frittata di cipolle | secondo | steps:passi candidati generici [1, 2] | da controllare |
| b94fa855-31e7-4fc2-b2eb-36565484417b | Radicchio alla griglia | contorno | steps:passi candidati generici [1, 2] | da controllare |
| b94fa855-31e7-4fc2-b2eb-36565484417b | Radicchio alla griglia | contorno | steps_en:passi candidati generici [2] | da controllare |
| b959174c-7d47-4492-bb93-cf365ec662ad | Gallette di riso con marmellata e frutta | colazione | steps:passi candidati generici [2] | da controllare |
| b959174c-7d47-4492-bb93-cf365ec662ad | Gallette di riso con marmellata e frutta | colazione | steps_en:passi candidati generici [1, 2] | da controllare |
| baa6fe68-63d7-471a-8d68-a50c78c2adc3 | Patate al rosmarino | contorno | steps:passi candidati generici [1, 2] | da controllare |
| baa6fe68-63d7-471a-8d68-a50c78c2adc3 | Patate al rosmarino | contorno | steps_en:passi candidati generici [4] | da controllare |
| bbb81e98-489c-4a2a-a821-9239c68e3a26 | Pollo e carciofi in padella | secondo | steps:passi candidati generici [2, 3] | da controllare |
| bbde6b6d-af1c-4385-ab79-35858f9cca25 | Polpette di lenticchie in padella | secondo | steps_en:passi candidati generici [3] | da controllare |
| be1f3dbc-88b4-420e-8d41-8827fd93a4ce | Baccalà con patate | secondo | steps:passi candidati generici [1, 2, 3] | da controllare |
| c0000001-0000-0000-0000-000000000001 | Yogurt con cereali e banana | colazione | steps:passi candidati generici [1, 2] | da controllare |
| c0000001-0000-0000-0000-000000000001 | Yogurt con cereali e banana | colazione | steps_en:passi candidati generici [1, 2] | da controllare |
| c0000001-0000-0000-0000-000000000002 | Fette biscottate con marmellata | colazione | steps:passi candidati generici [1, 2] | da controllare |
| c0000001-0000-0000-0000-000000000002 | Fette biscottate con marmellata | colazione | steps_en:passi candidati generici [2] | da controllare |
| c0000001-0000-0000-0000-000000000003 | Latte e cacao con pane | colazione | steps:passi candidati generici [1, 2] | da controllare |
| c0000001-0000-0000-0000-000000000003 | Latte e cacao con pane | colazione | steps_en:passi candidati generici [1, 2] | da controllare |
| c0000001-0000-0000-0000-000000000004 | Uova strapazzate con pane | colazione | steps:passi candidati generici [2] | da controllare |
| c0000001-0000-0000-0000-000000000004 | Uova strapazzate con pane | colazione | steps_en:passi candidati generici [2] | da controllare |
| c0000001-0000-0000-0000-000000000005 | Yogurt con mandorle e miele | colazione | steps:passi candidati generici [1] | da controllare |
| c0000001-0000-0000-0000-000000000005 | Yogurt con mandorle e miele | colazione | steps_en:passi candidati generici [1] | da controllare |
| c0000001-0000-0000-0000-000000000006 | Pane con ricotta e miele | colazione | steps:passi candidati generici [1, 2] | da controllare |
| c0000001-0000-0000-0000-000000000006 | Pane con ricotta e miele | colazione | steps_en:passi candidati generici [1, 2] | da controllare |
| c0000001-0000-0000-0000-000000000007 | Cereali con latte e kiwi | colazione | steps:passi candidati generici [1, 2] | da controllare |
| c0000001-0000-0000-0000-000000000007 | Cereali con latte e kiwi | colazione | steps_en:passi candidati generici [1, 2] | da controllare |
| c0000001-0000-0000-0000-000000000008 | Pane con mela e cannella | colazione | steps:passi candidati generici [1] | da controllare |
| c0000001-0000-0000-0000-000000000008 | Pane con mela e cannella | colazione | steps_en:passi candidati generici [1, 2] | da controllare |
| c0000001-0000-0000-0000-000000000009 | Fette biscottate con ricotta e pera | colazione | steps:passi candidati generici [1, 2] | da controllare |
| c0000001-0000-0000-0000-000000000009 | Fette biscottate con ricotta e pera | colazione | steps_en:passi candidati generici [1, 2] | da controllare |
| c0000001-0000-0000-0000-000000000015 | Salmone selvaggio al forno con okra e salvia | secondo | steps:passi candidati generici [2] | da controllare |
| c0000001-0000-0000-0000-000000000015 | Salmone selvaggio al forno con okra e salvia | secondo | steps_en:passi candidati generici [1] | da controllare |
| c0000001-0000-0000-0000-000000000023 | Petto di tacchino al forno con peperone rosso e salvia | secondo | steps:passi candidati generici [2] | da controllare |
| c0000001-0000-0000-0000-000000000023 | Petto di tacchino al forno con peperone rosso e salvia | secondo | steps_en:passi candidati generici [1] | da controllare |
| c0000001-0000-0000-0000-000000000029 | Pollo al forno con rapa e salvia | secondo | steps:passi candidati generici [1, 2] | da controllare |
| c0000001-0000-0000-0000-000000000029 | Pollo al forno con rapa e salvia | secondo | steps_en:passi candidati generici [1] | da controllare |
| c0000001-0000-0000-0000-000000000030 | Manzo magro al forno con zucca delicata e salvia | secondo | steps:passi candidati generici [2] | da controllare |
| c0000001-0000-0000-0000-000000000030 | Manzo magro al forno con zucca delicata e salvia | secondo | steps_en:passi candidati generici [2] | da controllare |
| c0000002-0000-0000-0000-000000000001 | Insalata di pomodori | contorno | steps:passi candidati generici [1, 2] | da controllare |
| c0000002-0000-0000-0000-000000000001 | Insalata di pomodori | contorno | steps_en:passi candidati generici [1, 2] | da controllare |
| c0000002-0000-0000-0000-000000000002 | Carote julienne | contorno | steps:passi candidati generici [1] | da controllare |
| c0000002-0000-0000-0000-000000000002 | Carote julienne | contorno | steps_en:passi candidati generici [1] | da controllare |
| c0000002-0000-0000-0000-000000000003 | Zucchine grigliate | contorno | steps:passi candidati generici [1, 2] | da controllare |
| c0000002-0000-0000-0000-000000000003 | Zucchine grigliate | contorno | steps_en:passi candidati generici [1] | da controllare |
| c0000002-0000-0000-0000-000000000005 | Broccoli al vapore | contorno | steps:passi candidati generici [2] | da controllare |
| c0000002-0000-0000-0000-000000000005 | Broccoli al vapore | contorno | steps_en:passi candidati generici [1, 2] | da controllare |
| c0000002-0000-0000-0000-000000000006 | Melanzane grigliate | contorno | steps:passi candidati generici [1, 2] | da controllare |
| c0000002-0000-0000-0000-000000000006 | Melanzane grigliate | contorno | steps_en:passi candidati generici [1, 2] | da controllare |
| c0000002-0000-0000-0000-000000000007 | Cavolfiore al forno | contorno | steps:passi candidati generici [1] | da controllare |
| c0000002-0000-0000-0000-000000000007 | Cavolfiore al forno | contorno | steps_en:passi candidati generici [1] | da controllare |
| c0000002-0000-0000-0000-000000000008 | Peperoni saltati | contorno | steps:passi candidati generici [1] | da controllare |
| c0000002-0000-0000-0000-000000000008 | Peperoni saltati | contorno | steps_en:passi candidati generici [1] | da controllare |
| c0000003-0000-0000-0000-000000000005 | 2 fette biscottate con marmellata | spuntino | steps:passi candidati generici [1] | da controllare |
| c0000003-0000-0000-0000-000000000005 | 2 fette biscottate con marmellata | spuntino | steps_en:passi candidati generici [1] | da controllare |
| c0000004-0000-0000-0000-000000000002 | Cioccolato fondente | dolce | steps:passi candidati generici [1] | da controllare |
| c0000004-0000-0000-0000-000000000003 | Mela cotta con cannella | dolce | steps:passi candidati generici [2] | da controllare |
| c0000004-0000-0000-0000-000000000003 | Mela cotta con cannella | dolce | steps_en:passi candidati generici [2] | da controllare |
| c0000004-0000-0000-0000-000000000004 | Yogurt con miele e mandorle | dolce | steps:passi candidati generici [1] | da controllare |
| c0000004-0000-0000-0000-000000000004 | Yogurt con miele e mandorle | dolce | steps_en:passi candidati generici [1] | da controllare |
| c0000004-0000-0000-0000-000000000009 | Crema al cioccolato | dolce | steps:passi candidati generici [1] | da controllare |
| c0013da8-5988-4dbf-9b3b-e6be89ffe149 | Sgombro al limone in padella | secondo | steps:passi candidati generici [3, 4] | da controllare |
| c0013da8-5988-4dbf-9b3b-e6be89ffe149 | Sgombro al limone in padella | secondo | steps_en:passi candidati generici [7] | da controllare |
| c1000001-0000-0000-0000-000000000003 | Polenta con funghi champignon | primo | steps:passi candidati generici [2] | da controllare |
| c1000001-0000-0000-0000-000000000003 | Polenta con funghi champignon | primo | steps_en:passi candidati generici [1, 2] | da controllare |
| c1000001-0000-0000-0000-000000000004 | Pasta con fave e pecorino | primo | steps:passi candidati generici [1] | da controllare |
| c1000001-0000-0000-0000-000000000004 | Pasta con fave e pecorino | primo | steps_en:passi candidati generici [1] | da controllare |
| c1000001-0000-0000-0000-000000000005 | Riso con lupini e verdure | primo | steps:passi candidati generici [1] | da controllare |
| c1000001-0000-0000-0000-000000000005 | Riso con lupini e verdure | primo | steps_en:passi candidati generici [1] | da controllare |
| c1000001-0000-0000-0000-000000000010 | Orzo con cavolo rapa | primo | steps:passi candidati generici [1, 2, 3] | da controllare |
| c1000001-0000-0000-0000-000000000010 | Orzo con cavolo rapa | primo | steps_en:passi candidati generici [1, 2, 3] | da controllare |
| c1000001-0000-0000-0000-000000000013 | Pasta con granchio | primo | steps:passi candidati generici [2] | da controllare |
| c1000001-0000-0000-0000-000000000013 | Pasta con granchio | primo | steps_en:passi candidati generici [2] | da controllare |
| c1000001-0000-0000-0000-000000000015 | Riso con topinambur | primo | steps:passi candidati generici [1, 3] | da controllare |
| c1000001-0000-0000-0000-000000000015 | Riso con topinambur | primo | steps_en:passi candidati generici [1, 3] | da controllare |
| c1000001-0000-0000-0000-000000000016 | Farro con pastinaca | primo | steps:passi candidati generici [1, 2, 3] | da controllare |
| c1000001-0000-0000-0000-000000000016 | Farro con pastinaca | primo | steps_en:passi candidati generici [1, 2, 3] | da controllare |
| c1000001-0000-0000-0000-000000000017 | Pasta con crescione e limone | primo | steps:passi candidati generici [1] | da controllare |
| c1000001-0000-0000-0000-000000000017 | Pasta con crescione e limone | primo | steps_en:passi candidati generici [1] | da controllare |
| c1000001-0000-0000-0000-000000000018 | Riso con valeriana e noci | primo | steps:passi candidati generici [1, 2] | da controllare |
| c1000001-0000-0000-0000-000000000018 | Riso con valeriana e noci | primo | steps_en:passi candidati generici [1, 2] | da controllare |
| c1000001-0000-0000-0000-000000000019 | Couscous con cicoria | primo | steps:passi candidati generici [1] | da controllare |
| c1000001-0000-0000-0000-000000000019 | Couscous con cicoria | primo | steps_en:passi candidati generici [1, 2] | da controllare |
| c1000001-0000-0000-0000-000000000020 | Orzo con taccole | primo | steps:passi candidati generici [1, 2, 3] | da controllare |
| c1000001-0000-0000-0000-000000000020 | Orzo con taccole | primo | steps_en:passi candidati generici [1, 2, 3] | da controllare |
| c1000001-0000-0000-0000-000000000036 | Polenta con verdure al forno | primo | steps:passi candidati generici [1] | da controllare |
| c1000001-0000-0000-0000-000000000036 | Polenta con verdure al forno | primo | steps_en:passi candidati generici [1] | da controllare |
| c2000001-0000-0000-0000-000000000003 | Nasello al forno | secondo | steps:passi candidati generici [2] | da controllare |
| c2000001-0000-0000-0000-000000000003 | Nasello al forno | secondo | steps_en:passi candidati generici [1, 7] | da controllare |
| c2000001-0000-0000-0000-000000000005 | Rombo al cartoccio | secondo | steps:passi candidati generici [2] | da controllare |
| c2000001-0000-0000-0000-000000000005 | Rombo al cartoccio | secondo | steps_en:passi candidati generici [1] | da controllare |
| c2000001-0000-0000-0000-000000000009 | Gamberetti in insalata | secondo | steps:passi candidati generici [2] | da controllare |
| c2000001-0000-0000-0000-000000000009 | Gamberetti in insalata | secondo | steps_en:passi candidati generici [3, 10] | da controllare |
| c2000001-0000-0000-0000-000000000017 | Cinghiale in umido | secondo | steps:passi candidati generici [1] | da controllare |
| c2000001-0000-0000-0000-000000000017 | Cinghiale in umido | secondo | steps_en:passi candidati generici [1] | da controllare |
| c2000001-0000-0000-0000-000000000018 | Fegato di vitello con cipolle | secondo | steps:passi candidati generici [1] | da controllare |
| c2000001-0000-0000-0000-000000000018 | Fegato di vitello con cipolle | secondo | steps_en:passi candidati generici [1] | da controllare |
| c2000001-0000-0000-0000-000000000041 | Vitello magro con crescione e maggiorana | secondo | steps:passi candidati generici [2] | da controllare |
| c2000001-0000-0000-0000-000000000041 | Vitello magro con crescione e maggiorana | secondo | steps_en:passi candidati generici [2] | da controllare |
| c2000001-0000-0000-0000-000000000042 | Platessa con crescione e maggiorana | secondo | steps:passi candidati generici [2] | da controllare |
| c2000001-0000-0000-0000-000000000042 | Platessa con crescione e maggiorana | secondo | steps_en:passi candidati generici [2] | da controllare |
| c2000001-0000-0000-0000-000000000049 | Platessa con porro e timo | secondo | steps:passi candidati generici [2] | da controllare |
| c2000001-0000-0000-0000-000000000049 | Platessa con porro e timo | secondo | steps_en:passi candidati generici [2] | da controllare |
| c2000001-0000-0000-0000-000000000051 | Vitello magro con rape rosse e maggiorana | secondo | steps:passi candidati generici [2] | da controllare |
| c2000001-0000-0000-0000-000000000051 | Vitello magro con rape rosse e maggiorana | secondo | steps_en:passi candidati generici [2] | da controllare |
| c2000001-0000-0000-0000-000000000052 | Petto di anatra con cavolini di Bruxelles e rosmarino | secondo | steps:passi candidati generici [2] | da controllare |
| c2000001-0000-0000-0000-000000000052 | Petto di anatra con cavolini di Bruxelles e rosmarino | secondo | steps_en:passi candidati generici [2] | da controllare |
| c2000001-0000-0000-0000-000000000054 | Capesante con cavolini di Bruxelles e salvia | secondo | steps:passi candidati generici [2] | da controllare |
| c2000001-0000-0000-0000-000000000054 | Capesante con cavolini di Bruxelles e salvia | secondo | steps_en:passi candidati generici [2] | da controllare |
| c2000001-0000-0000-0000-000000000055 | Vitello magro con indivia e timo | secondo | steps:passi candidati generici [2] | da controllare |
| c2000001-0000-0000-0000-000000000055 | Vitello magro con indivia e timo | secondo | steps_en:passi candidati generici [2] | da controllare |
| c2000001-0000-0000-0000-000000000058 | Merluzzo con indivia e timo | secondo | steps:passi candidati generici [2] | da controllare |
| c2000001-0000-0000-0000-000000000058 | Merluzzo con indivia e timo | secondo | steps_en:passi candidati generici [2] | da controllare |
| c2000001-0000-0000-0000-000000000061 | Platessa con rape rosse e rosmarino | secondo | steps:passi candidati generici [2] | da controllare |
| c2000001-0000-0000-0000-000000000061 | Platessa con rape rosse e rosmarino | secondo | steps_en:passi candidati generici [2] | da controllare |
| c2000001-0000-0000-0000-000000000065 | Vitello magro con crescione e rosmarino | secondo | steps:passi candidati generici [2] | da controllare |
| c2000001-0000-0000-0000-000000000065 | Vitello magro con crescione e rosmarino | secondo | steps_en:passi candidati generici [2] | da controllare |
| c43dcafd-8ef9-4a47-b42f-9caaaa27b1a7 | Cavolfiore al forno | contorno | steps:passi candidati generici [1, 2] | da controllare |
| c43dcafd-8ef9-4a47-b42f-9caaaa27b1a7 | Cavolfiore al forno | contorno | steps_en:passi candidati generici [1] | da controllare |
| c6000001-0000-0000-0000-000000000002 | Macedonia di anguria e melone | dolce | steps:passi candidati generici [4] | da controllare |
| c6000001-0000-0000-0000-000000000002 | Macedonia di anguria e melone | dolce | steps_en:passi candidati generici [4] | da controllare |
| c6000001-0000-0000-0000-000000000003 | Coppa di mirtilli e yogurt | dolce | steps:passi candidati generici [1, 2, 3, 4, 5] | da controllare |
| c6000001-0000-0000-0000-000000000003 | Coppa di mirtilli e yogurt | dolce | steps_en:passi candidati generici [1, 2, 4, 5] | da controllare |
| c6000001-0000-0000-0000-000000000006 | Composta di more | dolce | steps:passi candidati generici [1, 4] | da controllare |
| c6000001-0000-0000-0000-000000000006 | Composta di more | dolce | steps_en:passi candidati generici [1] | da controllare |
| c6000001-0000-0000-0000-000000000007 | Yogurt con fichi secchi | dolce | steps:passi candidati generici [1, 2, 4] | da controllare |
| c6000001-0000-0000-0000-000000000007 | Yogurt con fichi secchi | dolce | steps_en:passi candidati generici [2, 4] | da controllare |
| c6000001-0000-0000-0000-000000000010 | Macedonia con melagrana | dolce | steps:passi candidati generici [2, 3, 5, 6] | da controllare |
| c6000001-0000-0000-0000-000000000010 | Macedonia con melagrana | dolce | steps_en:passi candidati generici [2, 3, 5, 6] | da controllare |
| c6000001-0000-0000-0000-000000000015 | Composta di prugne e cannella | dolce | steps:passi candidati generici [1, 5] | da controllare |
| c6000001-0000-0000-0000-000000000015 | Composta di prugne e cannella | dolce | steps_en:passi candidati generici [1] | da controllare |
| c6059f08-b918-4137-9e01-d167c0d66e42 | Macedonia con yogurt di soia | colazione | steps_en:passi candidati generici [2] | da controllare |
| c860e56f-6d76-4154-b1bd-bcd399ae30f4 | Polpette di ceci | secondo | steps_en:passi candidati generici [3] | da controllare |
| cf307144-3424-4119-9082-e5294ea95cfe | Insalata di ceci pomodori e cetrioli | secondo | steps:passi candidati generici [5] | da controllare |
| cf307144-3424-4119-9082-e5294ea95cfe | Insalata di ceci pomodori e cetrioli | secondo | steps_en:passi candidati generici [5] | da controllare |
| d08437a4-b1fb-45eb-bc97-ccf8c9460f82 | Broccoli aglio e peperoncino | contorno | steps:passi candidati generici [1, 2] | da controllare |
| d08437a4-b1fb-45eb-bc97-ccf8c9460f82 | Broccoli aglio e peperoncino | contorno | steps_en:passi candidati generici [5] | da controllare |
| d09cc220-65b4-4e13-8c06-81200150b6b7 | Polpo e patate | secondo | steps:passi candidati generici [1, 2] | da controllare |
| d09cc220-65b4-4e13-8c06-81200150b6b7 | Polpo e patate | secondo | steps_en:passi candidati generici [5] | da controllare |
| d1000001-0000-0000-0000-000000000006 | Polenta di mais con funghi | primo | steps:passi candidati generici [2] | da controllare |
| d1000001-0000-0000-0000-000000000006 | Polenta di mais con funghi | primo | steps_en:passi candidati generici [2] | da controllare |
| d1000001-0000-0000-0000-000000000007 | Cereali con latte di mandorla | colazione | steps_en:passi candidati generici [1] | da controllare |
| d1000001-0000-0000-0000-000000000008 | Cereali con latte di soia | colazione | steps_en:passi candidati generici [1] | da controllare |
| d1000001-0000-0000-0000-000000000012 | Pane carasau con pomodoro | colazione | steps:passi candidati generici [1, 2] | da controllare |
| d1000001-0000-0000-0000-000000000012 | Pane carasau con pomodoro | colazione | steps_en:passi candidati generici [1, 2] | da controllare |
| d1000001-0000-0000-0000-000000000013 | Friselle con pomodoro e origano | colazione | steps:passi candidati generici [1] | da controllare |
| d1000001-0000-0000-0000-000000000013 | Friselle con pomodoro e origano | colazione | steps_en:passi candidati generici [1] | da controllare |
| d1000001-0000-0000-0000-000000000020 | Tonno fresco con friselle | secondo | steps:passi candidati generici [1, 2] | da controllare |
| d3c6cf5e-69e5-4683-abd3-85d86d8f830a | Zuppa di lenticchie | secondo | steps:passi candidati generici [1, 2] | da controllare |
| d3c6cf5e-69e5-4683-abd3-85d86d8f830a | Zuppa di lenticchie | secondo | steps_en:passi candidati generici [1] | da controllare |
| d458356c-24b6-4175-b4d4-b0677ca05fe8 | Branzino al limone in padella | secondo | steps:passi candidati generici [1, 2, 3] | da controllare |
| d4a4ccda-9773-4393-a4a4-5d9225a0258c | Gamberi e zucchine in padella | secondo | steps:passi candidati generici [1, 2] | da controllare |
| d4a4ccda-9773-4393-a4a4-5d9225a0258c | Gamberi e zucchine in padella | secondo | steps_en:passi candidati generici [2] | da controllare |
| d5e61b0e-efec-4602-bd1b-26dbeb087076 | Filetti di nasello in padella al limone | secondo | steps:passi candidati generici [5] | da controllare |
| d5e61b0e-efec-4602-bd1b-26dbeb087076 | Filetti di nasello in padella al limone | secondo | steps_en:passi candidati generici [5] | da controllare |
| d60d204e-35a1-4d24-98d5-fd3c18cf9dcd | Zucchine trifolate | contorno | steps:passi candidati generici [1] | da controllare |
| d8d806b9-aa31-4653-9122-3a7bed583cba | Maiale e mele in padella | secondo | steps:passi candidati generici [1, 2] | da controllare |
| dbe51147-6b61-4fad-bee3-f0ac86821226 | Cozze al pomodoro | secondo | steps:passi candidati generici [1, 2] | da controllare |
| dddddddd-0000-0000-0000-000000000001 | Insalata mista | contorno | steps:passi candidati generici [2, 3] | da controllare |
| dddddddd-0000-0000-0000-000000000001 | Insalata mista | contorno | steps_en:passi candidati generici [2, 3] | da controllare |
| e0d04f92-2280-4eaf-9704-027b1f50d34e | Bevanda vegetale con fiocchi di mais senza glutine | colazione | steps_en:passi candidati generici [2] | da controllare |
| e1111111-0000-0000-0000-000000000003 | Pasta con melanzane e pomodoro | primo | steps:passi candidati generici [2] | da controllare |
| e1111111-0000-0000-0000-000000000004 | Lenticchie in umido con carote | primo | steps:passi candidati generici [1] | da controllare |
| e1111111-0000-0000-0000-000000000004 | Lenticchie in umido con carote | primo | steps_en:passi candidati generici [1] | da controllare |
| e2222222-0000-0000-0000-000000000002 | Trota al forno con asparagi | secondo | steps:passi candidati generici [2, 3] | da controllare |
| e2222222-0000-0000-0000-000000000002 | Trota al forno con asparagi | secondo | steps_en:passi candidati generici [3] | da controllare |
| e2222222-0000-0000-0000-000000000004 | Petto di tacchino con cavolo | secondo | steps:passi candidati generici [3] | da controllare |
| e2222222-0000-0000-0000-000000000004 | Petto di tacchino con cavolo | secondo | steps_en:passi candidati generici [3] | da controllare |
| e45adac9-002d-497e-88a9-172e175373e6 | Frittata di broccoli | secondo | steps_en:passi candidati generici [1] | da controllare |
| e47bf4f2-ef8d-41f2-b22f-85096a8ad5ed | Pomodori al forno | contorno | steps:passi candidati generici [1] | da controllare |
| e47bf4f2-ef8d-41f2-b22f-85096a8ad5ed | Pomodori al forno | contorno | steps_en:passi candidati generici [1] | da controllare |
| e61a45ed-8bab-4bfb-a367-c6fe0f635e8d | Sardine gratinate veloci | secondo | steps:passi candidati generici [3] | da controllare |
| e61a45ed-8bab-4bfb-a367-c6fe0f635e8d | Sardine gratinate veloci | secondo | steps_en:passi candidati generici [1] | da controllare |
| e63b3c63-6e30-483b-b1c4-52a0c26bd687 | Cannellini all'aceto rosso con cipolla e pomodorini | secondo | steps_en:passi candidati generici [2] | da controllare |
| e6b06e0c-bc5d-4d3a-a09e-9eb3d2a5ae20 | Gamberi e finocchi | secondo | steps:passi candidati generici [1] | da controllare |
| eb83768a-b432-4e0b-a924-cb68c857d1ac | Caponata leggera | contorno | steps:passi candidati generici [1, 2] | da controllare |
| ebd4c848-3fd5-42f1-8fb2-2beeb71f7118 | Cavolfiore gratinato al forno | contorno | steps:passi candidati generici [2, 3] | da controllare |
| ebd4c848-3fd5-42f1-8fb2-2beeb71f7118 | Cavolfiore gratinato al forno | contorno | steps_en:passi candidati generici [3] | da controllare |
| ecddb9b8-6aaf-44de-aebc-fee009e7a509 | Lenticchie e spinaci in padella | secondo | steps:passi candidati generici [1, 2] | da controllare |
| ecddb9b8-6aaf-44de-aebc-fee009e7a509 | Lenticchie e spinaci in padella | secondo | steps_en:passi candidati generici [1] | da controllare |
| eef92929-8545-46bb-8525-6b4d1fe05850 | Fagioli rossi al rosmarino | secondo | steps:passi candidati generici [1, 2] | da controllare |
| f1000001-0000-0000-0000-000000000001 | Farro con zucca e funghi | primo | steps_en:passi candidati generici [2] | da controllare |
| f1000001-0000-0000-0000-000000000002 | Ceci e patate al forno | primo | steps:passi candidati generici [2] | da controllare |
| f1000001-0000-0000-0000-000000000002 | Ceci e patate al forno | primo | steps_en:passi candidati generici [2] | da controllare |
| f1000001-0000-0000-0000-000000000003 | Riso con carciofi | primo | steps:passi candidati generici [2] | da controllare |
| f1000001-0000-0000-0000-000000000003 | Riso con carciofi | primo | steps_en:passi candidati generici [2] | da controllare |
| f1000001-0000-0000-0000-000000000004 | Pasta con zucchine e mandorle | primo | steps:passi candidati generici [2, 3] | da controllare |
| f1000001-0000-0000-0000-000000000004 | Pasta con zucchine e mandorle | primo | steps_en:passi candidati generici [3] | da controllare |
| f1000001-0000-0000-0000-000000000005 | Lenticchie con pomodoro | primo | steps:passi candidati generici [1, 2, 3] | da controllare |
| f1000001-0000-0000-0000-000000000005 | Lenticchie con pomodoro | primo | steps_en:passi candidati generici [1, 2] | da controllare |
| f1000001-0000-0000-0000-000000000006 | Pasta con melanzane e peperoni | primo | steps:passi candidati generici [3] | da controllare |
| f1000001-0000-0000-0000-000000000006 | Pasta con melanzane e peperoni | primo | steps_en:passi candidati generici [3] | da controllare |
| f1000001-0000-0000-0000-000000000008 | Riso con spinaci e parmigiano | primo | steps:passi candidati generici [3] | da controllare |
| f1000001-0000-0000-0000-000000000008 | Riso con spinaci e parmigiano | primo | steps_en:passi candidati generici [3] | da controllare |
| f2000001-0000-0000-0000-000000000002 | Pollo con funghi | secondo | steps:passi candidati generici [1] | da controllare |
| f2000001-0000-0000-0000-000000000002 | Pollo con funghi | secondo | steps_en:passi candidati generici [1] | da controllare |
| f2000001-0000-0000-0000-000000000006 | Gamberi con pomodorini | secondo | steps:passi candidati generici [2] | da controllare |
| f27a67f4-1547-4455-8e6d-07b33f2ed596 | Pollo al limone e spinaci | secondo | steps:passi candidati generici [2, 3] | da controllare |
| f3000001-0000-0000-0000-000000000001 | Carciofi trifolati | contorno | steps:passi candidati generici [2] | da controllare |
| f3000001-0000-0000-0000-000000000001 | Carciofi trifolati | contorno | steps_en:passi candidati generici [2] | da controllare |
| f3000001-0000-0000-0000-000000000002 | Funghi trifolati | contorno | steps:passi candidati generici [2] | da controllare |
| f3000001-0000-0000-0000-000000000002 | Funghi trifolati | contorno | steps_en:passi candidati generici [2] | da controllare |
| f3000001-0000-0000-0000-000000000003 | Cavolo saltato | contorno | steps:passi candidati generici [2] | da controllare |
| f3000001-0000-0000-0000-000000000003 | Cavolo saltato | contorno | steps_en:passi candidati generici [2] | da controllare |
| f3000001-0000-0000-0000-000000000004 | Zucca al forno | contorno | steps:passi candidati generici [2] | da controllare |
| f3000001-0000-0000-0000-000000000004 | Zucca al forno | contorno | steps_en:passi candidati generici [2] | da controllare |
| f3000001-0000-0000-0000-000000000005 | Cipolle stufate | contorno | steps:passi candidati generici [2] | da controllare |
| f3000001-0000-0000-0000-000000000005 | Cipolle stufate | contorno | steps_en:passi candidati generici [2] | da controllare |
| f3000001-0000-0000-0000-000000000006 | Patate al forno | contorno | steps:passi candidati generici [2] | da controllare |
| f3000001-0000-0000-0000-000000000006 | Patate al forno | contorno | steps_en:passi candidati generici [2] | da controllare |
| f3000001-0000-0000-0000-000000000007 | Insalata di carote e arance | contorno | steps:passi candidati generici [1, 2, 3] | da controllare |
| f3000001-0000-0000-0000-000000000007 | Insalata di carote e arance | contorno | steps_en:passi candidati generici [1, 2, 3] | da controllare |
| f3000001-0000-0000-0000-000000000008 | Melanzane al forno | contorno | steps:passi candidati generici [1] | da controllare |
| f3000001-0000-0000-0000-000000000008 | Melanzane al forno | contorno | steps_en:passi candidati generici [1] | da controllare |
| f3000001-0000-0000-0000-000000000010 | Zucchine e carote julienne | contorno | steps:passi candidati generici [1] | da controllare |
| f3000001-0000-0000-0000-000000000010 | Zucchine e carote julienne | contorno | steps_en:passi candidati generici [1] | da controllare |
| f32a0ec0-bd0b-431a-8bcb-850d44a659f7 | Piselli e uova alla romana | secondo | steps:passi candidati generici [1] | da controllare |
| f4000001-0000-0000-0000-000000000002 | Yogurt con banana e cacao | colazione | steps:passi candidati generici [1] | da controllare |
| f4000001-0000-0000-0000-000000000002 | Yogurt con banana e cacao | colazione | steps_en:passi candidati generici [1] | da controllare |
| f4000001-0000-0000-0000-000000000003 | Cornflakes con latte e mandorle | colazione | steps:passi candidati generici [1, 2] | da controllare |
| f4000001-0000-0000-0000-000000000003 | Cornflakes con latte e mandorle | colazione | steps_en:passi candidati generici [1, 2] | da controllare |
| f4000001-0000-0000-0000-000000000006 | Yogurt con pera e noci | colazione | steps:passi candidati generici [1] | da controllare |
| f4000001-0000-0000-0000-000000000006 | Yogurt con pera e noci | colazione | steps_en:passi candidati generici [1, 2] | da controllare |
| f4000001-0000-0000-0000-000000000008 | Pane tostato con mandorle e banana | colazione | steps:passi candidati generici [1] | da controllare |
| f4000001-0000-0000-0000-000000000008 | Pane tostato con mandorle e banana | colazione | steps_en:passi candidati generici [1] | da controllare |
| f4000001-0000-0000-0000-000000000009 | Cornflakes con yogurt e kiwi | colazione | steps:passi candidati generici [1, 2] | da controllare |
| f4000001-0000-0000-0000-000000000009 | Cornflakes con yogurt e kiwi | colazione | steps_en:passi candidati generici [1, 2] | da controllare |
| f5000001-0000-0000-0000-000000000007 | Yogurt con banana e mandorle | spuntino | steps:passi candidati generici [1] | da controllare |
| f5000001-0000-0000-0000-000000000007 | Yogurt con banana e mandorle | spuntino | steps_en:passi candidati generici [1, 2] | da controllare |
| f5000001-0000-0000-0000-000000000010 | Pera e yogurt | spuntino | steps:passi candidati generici [1, 2] | da controllare |
| f5000001-0000-0000-0000-000000000010 | Pera e yogurt | spuntino | steps_en:passi candidati generici [1, 2] | da controllare |
| f6000001-0000-0000-0000-000000000001 | Yogurt con cioccolato fondente e noci | dolce | steps:passi candidati generici [1] | da controllare |
| f6000001-0000-0000-0000-000000000001 | Yogurt con cioccolato fondente e noci | dolce | steps_en:passi candidati generici [1] | da controllare |
| f6000001-0000-0000-0000-000000000002 | Banana con cioccolato fondente fuso | dolce | steps:passi candidati generici [1, 3] | da controllare |
| f6000001-0000-0000-0000-000000000002 | Banana con cioccolato fondente fuso | dolce | steps_en:passi candidati generici [3] | da controllare |
| f6000001-0000-0000-0000-000000000003 | Macedonia con mandorle | dolce | steps_en:passi candidati generici [2] | da controllare |
| f6000001-0000-0000-0000-000000000004 | Mele al forno con noci | dolce | steps:passi candidati generici [1, 2, 3] | da controllare |
| f6000001-0000-0000-0000-000000000004 | Mele al forno con noci | dolce | steps_en:passi candidati generici [2, 3] | da controllare |
| f6000001-0000-0000-0000-000000000007 | Budino di banana | dolce | steps:passi candidati generici [1] | da controllare |
| f6000001-0000-0000-0000-000000000007 | Budino di banana | dolce | steps_en:passi candidati generici [1] | da controllare |
| f6000001-0000-0000-0000-000000000010 | Kiwi con miele e mandorle | dolce | steps:passi candidati generici [1] | da controllare |
| f6000001-0000-0000-0000-000000000010 | Kiwi con miele e mandorle | dolce | steps_en:passi candidati generici [1] | da controllare |
| f7126097-76f3-4155-a0f1-cc2faf3119b5 | Orzo perlato | contorno | steps:passi candidati generici [1, 3] | da controllare |
| f7126097-76f3-4155-a0f1-cc2faf3119b5 | Orzo perlato | contorno | steps_en:passi candidati generici [1, 3] | da controllare |
| f7eaa72a-08b3-4124-b0a6-11519288465a | Tacchino ai funghi | secondo | steps:passi candidati generici [1, 2, 3] | da controllare |
| fdc0cd6b-53f1-4fb0-966f-8728c33fa23b | Frittata di spinaci e cipolla | secondo | steps:passi candidati generici [1, 2] | da controllare |
| fe51cad8-5beb-4cfc-8a69-12974154ddc7 | Uova e broccoli in padella | secondo | steps:passi candidati generici [1, 2] | da controllare |
| ff6d9cd1-4649-4f6b-9a8d-98174c1d69ef | Peperoni in padella | contorno | steps:passi candidati generici [1, 2] | da controllare |
| ffaeafc7-a2fa-4d78-8ca9-93c8ec7a4c1a | Merluzzo e pomodorini in padella | secondo | steps:passi candidati generici [1, 2, 3] | da controllare |
| ffbc14cd-3e91-459c-b35c-2a1fd4ef9cc3 | Uova sode con insalata di pomodori | secondo | steps:passi candidati generici [7] | da controllare |
| ffbc14cd-3e91-459c-b35c-2a1fd4ef9cc3 | Uova sode con insalata di pomodori | secondo | steps_en:passi candidati generici [7] | da controllare |

## passi_diversi

| dish_id | Piatto | Slot | Motivo | Certezza |
| --- | --- | --- | --- | --- |
| 032c3a28-343c-40d6-b89b-a96eb0ba45b3 | Orata e zucchine in padella | secondo | IT2 EN6 | certo |
| 04cf1610-3f4d-4dae-8ab1-aefffb9a8486 | Tacchino alla pizzaiola | secondo | IT2 EN7 | certo |
| 066def34-6d5d-473c-a4a7-b5c65c6b1d4f | Sarde in padella con finocchietto | secondo | IT3 EN7 | certo |
| 072c19c7-f72b-4d60-ac47-3378c2ff9ed8 | Pollo e funghi in padella | secondo | IT3 EN7 | certo |
| 09624782-535f-445a-836c-a34338a2b427 | Pasta integrale | contorno | IT3 EN5 | certo |
| 0a141969-42b0-4997-9d3d-ed96e0f9252d | Tacchino e melanzane in padella | secondo | IT3 EN6 | certo |
| 0bfe0d19-e5c6-4eef-8bfe-7fbea4f9d7d4 | Orata al forno con finocchi | secondo | IT2 EN7 | certo |
| 0ef5df81-a692-4f0c-b2b2-b4976236c57f | Sardine e finocchi in padella | secondo | IT3 EN6 | certo |
| 11111111-0001-0002-0001-000000000002 | Pollo con due contorni | secondo | IT7 EN8 | certo |
| 1376803e-3490-44de-a3be-6b05360ff0ce | Merluzzo e finocchi in padella | secondo | IT3 EN6 | certo |
| 15aaf1a1-f640-49d1-8978-a3c4879d55fb | Pollo e zucchine alla griglia | secondo | IT2 EN6 | certo |
| 1927a7c6-1b30-4d74-bde0-cd29d2800d50 | Sgombro in agrodolce | secondo | IT2 EN7 | certo |
| 19b48973-4dac-4d7a-afd4-093ceb98cb1c | Melanzane al forno con mozzarella | secondo | IT2 EN7 | certo |
| 1c286654-4cf5-4781-b115-bb12687bf91a | Insalata di rucola e pomodorini | contorno | IT2 EN4 | certo |
| 1c7fce71-8b53-4e58-83aa-3ac4d12e7317 | Lenticchie in umido veloci | secondo | IT3 EN7 | certo |
| 22222222-0001-0002-0001-000000000002 | Merluzzo con due contorni | secondo | IT6 EN7 | certo |
| 223fd071-939b-407c-b153-cfa246edd72b | Pollo e pomodori in padella | secondo | IT2 EN6 | certo |
| 25cf34b5-2e46-443f-86ca-0fe618f9e463 | Cicoria ripassata | contorno | IT2 EN4 | certo |
| 2738af3f-62ed-46fa-930f-885b985d2a0c | Uova in purgatorio | secondo | IT4 EN7 | certo |
| 290dd7e9-353e-4a51-b9de-03d03c9cb299 | Carote al limone e prezzemolo | contorno | IT2 EN5 | certo |
| 2945e33c-a52f-42e4-b11a-846aa53a46c3 | Insalata di uova e verdure | secondo | IT3 EN6 | certo |
| 2aaba05e-e850-41f3-a9ab-c1c2fb959ad4 | Spinaci al limone | contorno | IT2 EN4 | certo |
| 2b32550a-6d31-497f-a92c-89138f66f491 | Fagioli e cavolo riccio in padella | secondo | IT2 EN6 | certo |
| 2bff380e-430e-4315-b04e-39cef7d60997 | Insalata di tonno e fagioli | secondo | IT3 EN7 | certo |
| 2f64e569-94d4-42b6-bdfc-731bd6c9dae6 | Branzino all'acqua pazza | secondo | IT2 EN7 | certo |
| 32835875-5e29-4af0-a225-955bbb142e0c | Carciofi in padella | contorno | IT2 EN5 | certo |
| 33333333-0001-0002-0001-000000000002 | Fagioli con verdure | secondo | IT5 EN8 | certo |
| 33713408-da18-409f-a88a-af40a256efba | Melanzane a funghetto | contorno | IT2 EN5 | certo |
| 33a16ffd-8333-4672-90e4-75718b384269 | Merluzzo con cavolo riccio | secondo | IT3 EN6 | certo |
| 33fd4b58-0cb4-4695-a423-657371896880 | Orata al forno con pomodorini | secondo | IT3 EN7 | certo |
| 3b9de306-bf43-4412-8c2a-99252ad9125f | Cipolle al forno | contorno | IT2 EN5 | certo |
| 3cd21c4e-760a-423d-b81d-1fd9704bbec5 | Sardine e pomodori in padella | secondo | IT3 EN6 | certo |
| 43cb8d0c-4fbd-4874-ac50-9e9b371a1f1f | Patate lesse | contorno | IT4 EN5 | certo |
| 44444444-0001-0002-0001-000000000002 | Salmone con due contorni | secondo | IT4 EN8 | certo |
| 46c211d5-aabf-4b97-a428-453441e8337c | Salmone e cavolo verza | secondo | IT2 EN6 | certo |
| 46fc23bb-330b-41aa-ac62-65ebca6f01a7 | Sgombro e rucola | secondo | IT2 EN6 | certo |
| 48c9f7e6-654b-45a7-bff2-3ee7d5bd9eaf | Vitello ai funghi | secondo | IT3 EN6 | certo |
| 49049b50-9e12-4f3f-96be-40144163943b | Salmone alla piastra con rucola | secondo | IT4 EN7 | certo |
| 4d4581d4-1903-453a-a460-941ba99f4b3b | Uova e peperoni in padella | secondo | IT3 EN6 | certo |
| 4d8e9437-84b1-4022-8b7e-9820ed3a95c9 | Verza stufata | contorno | IT2 EN5 | certo |
| 53299885-d661-410b-836f-615f4ab3891d | Branzino e zucchine in padella | secondo | IT3 EN6 | certo |
| 53ac22fe-96b3-4b5e-b628-20c67cb77d4d | Peperonata con uova | secondo | IT2 EN7 | certo |
| 53fa0f8f-8079-4ba0-b64a-9ba3aa3f18d9 | Petto di tacchino al timo | secondo | IT4 EN7 | certo |
| 53fafcd9-8d17-425c-95f8-e3c09a04cd8a | Uova e cavolo verza | secondo | IT2 EN6 | certo |
| 5a7b2d90-c4b0-4c1e-85e1-8676c9412e37 | Insalata di ceci e verdure | secondo | IT3 EN6 | certo |
| 5c26e1c4-ebd3-4777-841a-21c6d4dd66f2 | Couscous integrale | contorno | IT3 EN4 | certo |
| 5ec9b0d2-d57e-4ab7-8c95-6fd94bd0541f | Merluzzo e broccoli al forno | secondo | IT2 EN6 | certo |
| 5fc9770b-ffc8-4ce7-b162-afbac08ead7e | Fagiolini all'agro | contorno | IT2 EN4 | certo |
| 652bc760-3ee0-4fef-9a3d-68f554861ca3 | Zucca al forno con rosmarino | contorno | IT2 EN5 | certo |
| 6532246c-6d12-45d7-921c-60be6975a4a8 | Coniglio alle erbe | secondo | IT2 EN7 | certo |
| 65e3b8ed-d956-4944-bdc7-f5d98051d2a2 | Riso integrale | contorno | IT3 EN5 | certo |
| 69f80bbd-ae77-4348-822c-310bd9285ca9 | Gamberi aglio e prezzemolo | secondo | IT4 EN7 | certo |
| 73c7002a-06e5-4b00-851c-896758095572 | Vitello al limone | secondo | IT3 EN7 | certo |
| 74cc6128-5d99-425e-9bc6-2c919686ffac | Pollo e peperoni in padella | secondo | IT2 EN6 | certo |
| 77777777-0001-0002-0001-000000000002 | Salmone con cavolfiore | secondo | IT4 EN7 | certo |
| 79e3717f-7c58-4b0b-ab72-9da12a5b3e9a | Pollo alla cacciatora | secondo | IT3 EN7 | certo |
| 7a7fdbe0-9e8e-4d6d-88de-e27a69d5b686 | Ceci e spinaci in padella | secondo | IT3 EN6 | certo |
| 7accdf5b-94f6-4a02-aa00-479e294d0704 | Seppie in umido | secondo | IT2 EN7 | certo |
| 7b13a60b-59b2-49ba-8abe-dd5c6444b399 | Tonno e fagioli con rucola | secondo | IT3 EN6 | certo |
| 7c2eee64-043b-459d-bdaa-85f6e4da55e5 | Tacchino e verza in padella | secondo | IT2 EN6 | certo |
| 7ec6212f-a46a-4361-a375-4cf5fab03e67 | Ceci arrostiti al timo con zucca e balsamico | secondo | IT3 EN5 | certo |
| 82196ad1-441e-451d-9326-e2603423016f | Tacchino e carciofi in padella | secondo | IT3 EN6 | certo |
| 85e5ecfa-f2c7-4f03-9ada-8bc932e5b0fa | Lupini con finocchi, arancia e aceto | secondo | IT3 EN5 | certo |
| 8aff5843-2bf3-4f78-acc3-49d05945d35d | Spinaci e uova in padella | secondo | IT3 EN7 | certo |
| 8bb74269-17fc-4e3a-9676-0944eefdfdf3 | Sgombro e patate al forno | secondo | IT3 EN6 | certo |
| 8d57b79e-34d4-40e6-80a3-581f86bc4dac | Pollo alle erbe con broccoli | secondo | IT3 EN6 | certo |
| 95167b59-8550-4b85-95b9-0b3d34a437ea | Pollo alla griglia con rosmarino | secondo | IT4 EN7 | certo |
| 96bbdb2f-9380-41ca-b8a3-252208449af7 | Maiale al finocchio in padella | secondo | IT2 EN6 | certo |
| 9c2d00ff-af93-414c-9cc5-47e5715db659 | Gamberi e pomodorini in padella | secondo | IT2 EN6 | certo |
| 9ffec7b2-e67d-4434-91d5-83b7b8506431 | Orata e verdure al forno | secondo | IT3 EN6 | certo |
| a070a043-a86b-4f04-a723-19f3e89cf47b | Merluzzo in padella al limone | secondo | IT4 EN7 | certo |
| a2900001-0000-0000-0000-000000000003 | Seppie con piselli | secondo | IT2 EN8 | certo |
| a2900001-0000-0000-0000-000000000004 | Polpo con patate | secondo | IT2 EN8 | certo |
| a2900001-0000-0000-0000-000000000011 | Tacchino con porri | secondo | IT2 EN8 | certo |
| a2900001-0000-0000-0000-000000000013 | Trota con finocchi | secondo | IT2 EN8 | certo |
| a2900001-0000-0000-0000-000000000014 | Manzo con cavoletti | secondo | IT2 EN7 | certo |
| a2977fa2-197b-49e1-a2db-47544245a32d | Scaloppine al limone | secondo | IT3 EN7 | certo |
| a3ff8f9c-c434-410b-83aa-e41490f5acfa | Branzino e finocchi al forno | secondo | IT2 EN6 | certo |
| a72417f4-86e3-45c9-871d-fdd5d9e22aa2 | Tonno fresco alla siciliana | secondo | IT2 EN7 | certo |
| a84fc16e-cfe9-42b7-9758-433bc86b8945 | Involtini di tacchino leggeri | secondo | IT2 EN7 | certo |
| a9488b47-aeb1-4985-a084-fb4eb8247c14 | Insalata di finocchi | contorno | IT2 EN4 | certo |
| ab40e566-ce8f-4332-a8c8-4a7014b79254 | Tonno fresco e pomodorini | secondo | IT2 EN6 | certo |
| b2a00001-0000-0000-0000-000000000001 | Branzino al forno con limone | secondo | IT2 EN9 | certo |
| b2a00001-0000-0000-0000-000000000002 | Orata alla griglia | secondo | IT1 EN10 | certo |
| b2a00001-0000-0000-0000-000000000004 | Acciughe marinate | secondo | IT1 EN9 | certo |
| b2a00001-0000-0000-0000-000000000006 | Lonza di maiale con verdure | secondo | IT2 EN9 | certo |
| b2a00001-0000-0000-0000-000000000007 | Vitello con funghi | secondo | IT2 EN9 | certo |
| b2a00001-0000-0000-0000-000000000008 | Pollo coscia al forno con patate | secondo | IT2 EN9 | certo |
| b2a00001-0000-0000-0000-000000000014 | Branzino con carciofi | secondo | IT1 EN9 | certo |
| b2a00001-0000-0000-0000-000000000015 | Sgombro con finocchi | secondo | IT1 EN9 | certo |
| b2a00001-0000-0000-0000-000000000016 | Pollo coscia con cavolo verza | secondo | IT2 EN9 | certo |
| b5ba0c0b-9fd0-4405-8fbe-2891ae05cc17 | Cavolo nero saltato | contorno | IT2 EN5 | certo |
| b6d7fce8-3d7b-4c07-b88a-bb6bf3eaa8a3 | Pollo e broccoli al forno | secondo | IT2 EN6 | certo |
| b7e7d64c-3767-4ea1-8435-db3a760d2e14 | Salmone e finocchi in padella | secondo | IT3 EN6 | certo |
| b80d2db0-0ddd-48d4-8fa5-a702efeee666 | Frittata di cipolle | secondo | IT2 EN7 | certo |
| b94fa855-31e7-4fc2-b2eb-36565484417b | Radicchio alla griglia | contorno | IT2 EN5 | certo |
| baa6fe68-63d7-471a-8d68-a50c78c2adc3 | Patate al rosmarino | contorno | IT2 EN5 | certo |
| bbb81e98-489c-4a2a-a821-9239c68e3a26 | Pollo e carciofi in padella | secondo | IT3 EN6 | certo |
| be1f3dbc-88b4-420e-8d41-8827fd93a4ce | Baccalà con patate | secondo | IT3 EN7 | certo |
| c0000001-0000-0000-0000-000000000015 | Salmone selvaggio al forno con okra e salvia | secondo | IT2 EN10 | certo |
| c0000001-0000-0000-0000-000000000023 | Petto di tacchino al forno con peperone rosso e salvia | secondo | IT2 EN9 | certo |
| c0000001-0000-0000-0000-000000000029 | Pollo al forno con rapa e salvia | secondo | IT2 EN10 | certo |
| c0000001-0000-0000-0000-000000000030 | Manzo magro al forno con zucca delicata e salvia | secondo | IT2 EN10 | certo |
| c0013da8-5988-4dbf-9b3b-e6be89ffe149 | Sgombro al limone in padella | secondo | IT4 EN7 | certo |
| c2000001-0000-0000-0000-000000000003 | Nasello al forno | secondo | IT2 EN9 | certo |
| c2000001-0000-0000-0000-000000000005 | Rombo al cartoccio | secondo | IT2 EN10 | certo |
| c2000001-0000-0000-0000-000000000009 | Gamberetti in insalata | secondo | IT2 EN10 | certo |
| c43dcafd-8ef9-4a47-b42f-9caaaa27b1a7 | Cavolfiore al forno | contorno | IT2 EN5 | certo |
| d08437a4-b1fb-45eb-bc97-ccf8c9460f82 | Broccoli aglio e peperoncino | contorno | IT2 EN5 | certo |
| d09cc220-65b4-4e13-8c06-81200150b6b7 | Polpo e patate | secondo | IT2 EN7 | certo |
| d1000001-0000-0000-0000-000000000020 | Tonno fresco con friselle | secondo | IT2 EN9 | certo |
| d3c6cf5e-69e5-4683-abd3-85d86d8f830a | Zuppa di lenticchie | secondo | IT2 EN7 | certo |
| d458356c-24b6-4175-b4d4-b0677ca05fe8 | Branzino al limone in padella | secondo | IT4 EN7 | certo |
| d4a4ccda-9773-4393-a4a4-5d9225a0258c | Gamberi e zucchine in padella | secondo | IT2 EN6 | certo |
| d60d204e-35a1-4d24-98d5-fd3c18cf9dcd | Zucchine trifolate | contorno | IT2 EN5 | certo |
| d8d806b9-aa31-4653-9122-3a7bed583cba | Maiale e mele in padella | secondo | IT2 EN6 | certo |
| dbe51147-6b61-4fad-bee3-f0ac86821226 | Cozze al pomodoro | secondo | IT2 EN7 | certo |
| e47bf4f2-ef8d-41f2-b22f-85096a8ad5ed | Pomodori al forno | contorno | IT2 EN5 | certo |
| e61a45ed-8bab-4bfb-a367-c6fe0f635e8d | Sardine gratinate veloci | secondo | IT3 EN7 | certo |
| e63b3c63-6e30-483b-b1c4-52a0c26bd687 | Cannellini all'aceto rosso con cipolla e pomodorini | secondo | IT3 EN5 | certo |
| e6b06e0c-bc5d-4d3a-a09e-9eb3d2a5ae20 | Gamberi e finocchi | secondo | IT2 EN6 | certo |
| eb83768a-b432-4e0b-a924-cb68c857d1ac | Caponata leggera | contorno | IT2 EN6 | certo |
| ecddb9b8-6aaf-44de-aebc-fee009e7a509 | Lenticchie e spinaci in padella | secondo | IT2 EN6 | certo |
| eef92929-8545-46bb-8525-6b4d1fe05850 | Fagioli rossi al rosmarino | secondo | IT2 EN7 | certo |
| f27a67f4-1547-4455-8e6d-07b33f2ed596 | Pollo al limone e spinaci | secondo | IT3 EN6 | certo |
| f7eaa72a-08b3-4124-b0a6-11519288465a | Tacchino ai funghi | secondo | IT3 EN6 | certo |
| fd453211-c2cf-4ab4-bc0f-eda592f03d3f | Fave e piselli alla menta con aceto bianco | secondo | IT3 EN5 | certo |
| fdc0cd6b-53f1-4fb0-966f-8728c33fa23b | Frittata di spinaci e cipolla | secondo | IT2 EN6 | certo |
| fe51cad8-5beb-4cfc-8a69-12974154ddc7 | Uova e broccoli in padella | secondo | IT2 EN6 | certo |
| ff6d9cd1-4649-4f6b-9a8d-98174c1d69ef | Peperoni in padella | contorno | IT2 EN5 | certo |
| ffaeafc7-a2fa-4d78-8ca9-93c8ec7a4c1a | Merluzzo e pomodorini in padella | secondo | IT3 EN6 | certo |

## ingrediente_titolo

| dish_id | Piatto | Slot | Motivo | Certezza |
| --- | --- | --- | --- | --- |
| c0000001-0000-0000-0000-000000000004 | Uova strapazzate con pane | colazione | Titolo contiene rapa,non rilevato negli ingredienti (sinonimi/varietà da verificare). | da controllare |

## tempo_implausibile

| dish_id | Piatto | Slot | Motivo | Certezza |
| --- | --- | --- | --- | --- |

## campi_mancanti

| dish_id | Piatto | Slot | Motivo | Certezza |
| --- | --- | --- | --- | --- |
| c3000001-0000-0000-0000-000000000006 | Taccole saltate | contorno | ruoli_coperti | certo |
| f6000001-0000-0000-0000-000000000005 | Crema di ricotta e cacao | dolce | profilo | certo |

## perimetro_culinario

| dish_id | Piatto | Slot | Motivo | Certezza |
| --- | --- | --- | --- | --- |
| 5c26e1c4-ebd3-4777-841a-21c6d4dd66f2 | Couscous integrale | contorno | Nome candidato non di casa italiana;paese=mediterraneo_generico,profilo=neutro. | da controllare |
| 660082a3-b74c-4501-a8ac-0a58386fb18f | Tofu in padella con zucchine | secondo | Nome candidato non di casa italiana;paese=italia,profilo=mediterraneo. | da controllare |
| b1a00001-0000-0000-0000-000000000003 | Couscous con verdure miste | primo | Nome candidato non di casa italiana;paese=italia,profilo=neutro. | da controllare |
| b1a00001-0000-0000-0000-000000000009 | Couscous con ceci | primo | Nome candidato non di casa italiana;paese=italia,profilo=neutro. | da controllare |
| b1a00001-0000-0000-0000-000000000017 | Couscous con verdure e mandorle | primo | Nome candidato non di casa italiana;paese=italia,profilo=neutro. | da controllare |
| c0000001-0000-0000-0000-000000000015 | Salmone selvaggio al forno con okra e salvia | secondo | Nome candidato non di casa italiana;paese=italia,profilo=mediterraneo. | da controllare |
| c1000001-0000-0000-0000-000000000019 | Couscous con cicoria | primo | Nome candidato non di casa italiana;paese=italia,profilo=neutro. | da controllare |

## piatti_base

| dish_id | Piatto | Slot | Motivo | Certezza |
| --- | --- | --- | --- | --- |
| 09624782-535f-445a-836c-a34338a2b427 | Pasta integrale | contorno | Base semplice o farinata con ruolo proteico usata come portata;valutare secondo il brief. | da controllare |
| 0e1b7e2e-769e-4dbb-aded-fee28989712f | Polenta | contorno | Base semplice o farinata con ruolo proteico usata come portata;valutare secondo il brief. | da controllare |
| 1701f535-9e7e-4263-820e-c9c63f547f7c | Farinata di ceci | secondo | Base semplice o farinata con ruolo proteico usata come portata;valutare secondo il brief. | da controllare |
| 2d0adf98-0670-486e-985d-ddc3b11bc6b9 | Farro perlato | contorno | Base semplice o farinata con ruolo proteico usata come portata;valutare secondo il brief. | da controllare |
| 65e3b8ed-d956-4944-bdc7-f5d98051d2a2 | Riso integrale | contorno | Base semplice o farinata con ruolo proteico usata come portata;valutare secondo il brief. | da controllare |
| f7126097-76f3-4155-a0f1-cc2faf3119b5 | Orzo perlato | contorno | Base semplice o farinata con ruolo proteico usata come portata;valutare secondo il brief. | da controllare |

## sale_non_ingrediente

| dish_id | Piatto | Slot | Motivo | Certezza |
| --- | --- | --- | --- | --- |
| 032c3a28-343c-40d6-b89b-a96eb0ba45b3 | Orata e zucchine in padella | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 04cf1610-3f4d-4dae-8ab1-aefffb9a8486 | Tacchino alla pizzaiola | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 09624782-535f-445a-836c-a34338a2b427 | Pasta integrale | contorno | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 0a141969-42b0-4997-9d3d-ed96e0f9252d | Tacchino e melanzane in padella | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 0bfe0d19-e5c6-4eef-8bfe-7fbea4f9d7d4 | Orata al forno con finocchi | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 11111111-0001-0002-0001-000000000002 | Pollo con due contorni | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 1376803e-3490-44de-a3be-6b05360ff0ce | Merluzzo e finocchi in padella | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 15aaf1a1-f640-49d1-8978-a3c4879d55fb | Pollo e zucchine alla griglia | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 19b48973-4dac-4d7a-afd4-093ceb98cb1c | Melanzane al forno con mozzarella | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 1c286654-4cf5-4781-b115-bb12687bf91a | Insalata di rucola e pomodorini | contorno | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 1c7fce71-8b53-4e58-83aa-3ac4d12e7317 | Lenticchie in umido veloci | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 22222222-0001-0002-0001-000000000002 | Merluzzo con due contorni | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 223fd071-939b-407c-b153-cfa246edd72b | Pollo e pomodori in padella | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 2738af3f-62ed-46fa-930f-885b985d2a0c | Uova in purgatorio | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 2945e33c-a52f-42e4-b11a-846aa53a46c3 | Insalata di uova e verdure | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 2bff380e-430e-4315-b04e-39cef7d60997 | Insalata di tonno e fagioli | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 2f64e569-94d4-42b6-bdfc-731bd6c9dae6 | Branzino all'acqua pazza | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 33333333-0001-0001-0001-000000000001 | Pasta al pomodoro e parmigiano | primo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 33333333-0001-0002-0001-000000000002 | Fagioli con verdure | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 33713408-da18-409f-a88a-af40a256efba | Melanzane a funghetto | contorno | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 33a16ffd-8333-4672-90e4-75718b384269 | Merluzzo con cavolo riccio | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 33fd4b58-0cb4-4695-a423-657371896880 | Orata al forno con pomodorini | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 3cd21c4e-760a-423d-b81d-1fd9704bbec5 | Sardine e pomodori in padella | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 44444444-0001-0001-0001-000000000001 | Uova con patate e verdura | primo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 44444444-0001-0002-0001-000000000002 | Salmone con due contorni | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 45754750-9c4f-4d16-a590-460258cbb5a5 | Insalata di lenticchie con sedano e carote | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 46fc23bb-330b-41aa-ac62-65ebca6f01a7 | Sgombro e rucola | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 48c9f7e6-654b-45a7-bff2-3ee7d5bd9eaf | Vitello ai funghi | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 49049b50-9e12-4f3f-96be-40144163943b | Salmone alla piastra con rucola | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 4d8e9437-84b1-4022-8b7e-9820ed3a95c9 | Verza stufata | contorno | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 53299885-d661-410b-836f-615f4ab3891d | Branzino e zucchine in padella | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 53a4eb0d-3695-48fd-97c9-c92f640f64c7 | Insalata tiepida di borlotti con cipolla rossa | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 53ac22fe-96b3-4b5e-b628-20c67cb77d4d | Peperonata con uova | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 53fa0f8f-8079-4ba0-b64a-9ba3aa3f18d9 | Petto di tacchino al timo | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 55817889-0e8f-430a-88e0-267f93e672ed | Vitello e zucchine in padella | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 5a7b2d90-c4b0-4c1e-85e1-8676c9412e37 | Insalata di ceci e verdure | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 5c26e1c4-ebd3-4777-841a-21c6d4dd66f2 | Couscous integrale | contorno | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 5ec9b0d2-d57e-4ab7-8c95-6fd94bd0541f | Merluzzo e broccoli al forno | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 5fc9770b-ffc8-4ce7-b162-afbac08ead7e | Fagiolini all'agro | contorno | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 652bc760-3ee0-4fef-9a3d-68f554861ca3 | Zucca al forno con rosmarino | contorno | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 66666666-0001-0001-0001-000000000001 | Riso con carote e cipolla | primo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 73c7002a-06e5-4b00-851c-896758095572 | Vitello al limone | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 77777777-0001-0002-0001-000000000002 | Salmone con cavolfiore | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 77eff15b-f845-4093-9209-4e5dc20d8476 | Fagioli all'uccelletto | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 7a7fdbe0-9e8e-4d6d-88de-e27a69d5b686 | Ceci e spinaci in padella | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 7b13a60b-59b2-49ba-8abe-dd5c6444b399 | Tonno e fagioli con rucola | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 7ff5dc67-c16d-4fb4-abab-97038fd1cf89 | Frittata di zucchine | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 85e5ecfa-f2c7-4f03-9ada-8bc932e5b0fa | Lupini con finocchi, arancia e aceto | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 8b168db5-ea79-4fda-83b6-806d773462c5 | Patate al forno | contorno | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 8bb74269-17fc-4e3a-9676-0944eefdfdf3 | Sgombro e patate al forno | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 95167b59-8550-4b85-95b9-0b3d34a437ea | Pollo alla griglia con rosmarino | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 96bbdb2f-9380-41ca-b8a3-252208449af7 | Maiale al finocchio in padella | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| 9ffec7b2-e67d-4434-91d5-83b7b8506431 | Orata e verdure al forno | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| a070a043-a86b-4f04-a723-19f3e89cf47b | Merluzzo in padella al limone | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| a2900001-0000-0000-0000-000000000003 | Seppie con piselli | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| a2900001-0000-0000-0000-000000000004 | Polpo con patate | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| a2900001-0000-0000-0000-000000000011 | Tacchino con porri | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| a2900001-0000-0000-0000-000000000013 | Trota con finocchi | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| a2900001-0000-0000-0000-000000000014 | Manzo con cavoletti | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| a2977fa2-197b-49e1-a2db-47544245a32d | Scaloppine al limone | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| a3485427-647e-46dc-97b4-2e0df4960bf1 | Frittata ai funghi | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| a3ff8f9c-c434-410b-83aa-e41490f5acfa | Branzino e finocchi al forno | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| a9488b47-aeb1-4985-a084-fb4eb8247c14 | Insalata di finocchi | contorno | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| ab40e566-ce8f-4332-a8c8-4a7014b79254 | Tonno fresco e pomodorini | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| b2a00001-0000-0000-0000-000000000001 | Branzino al forno con limone | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| b2a00001-0000-0000-0000-000000000002 | Orata alla griglia | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| b2a00001-0000-0000-0000-000000000006 | Lonza di maiale con verdure | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| b2a00001-0000-0000-0000-000000000007 | Vitello con funghi | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| b2a00001-0000-0000-0000-000000000008 | Pollo coscia al forno con patate | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| b2a00001-0000-0000-0000-000000000014 | Branzino con carciofi | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| b2a00001-0000-0000-0000-000000000015 | Sgombro con finocchi | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| b2a00001-0000-0000-0000-000000000016 | Pollo coscia con cavolo verza | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| b6d7fce8-3d7b-4c07-b88a-bb6bf3eaa8a3 | Pollo e broccoli al forno | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| b80d2db0-0ddd-48d4-8fa5-a702efeee666 | Frittata di cipolle | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| baa6fe68-63d7-471a-8d68-a50c78c2adc3 | Patate al rosmarino | contorno | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| be1f3dbc-88b4-420e-8d41-8827fd93a4ce | Baccalà con patate | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| c0000001-0000-0000-0000-000000000015 | Salmone selvaggio al forno con okra e salvia | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| c0000001-0000-0000-0000-000000000023 | Petto di tacchino al forno con peperone rosso e salvia | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| c0000001-0000-0000-0000-000000000029 | Pollo al forno con rapa e salvia | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| c0000001-0000-0000-0000-000000000030 | Manzo magro al forno con zucca delicata e salvia | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| c0013da8-5988-4dbf-9b3b-e6be89ffe149 | Sgombro al limone in padella | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| c2000001-0000-0000-0000-000000000003 | Nasello al forno | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| c2000001-0000-0000-0000-000000000005 | Rombo al cartoccio | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| c2000001-0000-0000-0000-000000000009 | Gamberetti in insalata | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| c2000001-0000-0000-0000-000000000045 | Merluzzo con rape rosse e salvia | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| c2000001-0000-0000-0000-000000000046 | Platessa con scarola e maggiorana | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| c2000001-0000-0000-0000-000000000059 | Vitello magro con scarola e salvia | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| c2000001-0000-0000-0000-000000000064 | Vitello magro con cavolini di Bruxelles e rosmarino | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| c2000001-0000-0000-0000-000000000067 | Merluzzo con scarola e timo | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| c2000001-0000-0000-0000-000000000068 | Quaglia con scarola e maggiorana | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| c2000001-0000-0000-0000-000000000070 | Platessa con rape rosse e maggiorana | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| c43dcafd-8ef9-4a47-b42f-9caaaa27b1a7 | Cavolfiore al forno | contorno | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| d09cc220-65b4-4e13-8c06-81200150b6b7 | Polpo e patate | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| d1000001-0000-0000-0000-000000000020 | Tonno fresco con friselle | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| d3000001-0000-0000-0000-000000000071 | Pasta integrale con salmone e cavolo | primo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| d3c6cf5e-69e5-4683-abd3-85d86d8f830a | Zuppa di lenticchie | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| d458356c-24b6-4175-b4d4-b0677ca05fe8 | Branzino al limone in padella | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| d8d806b9-aa31-4653-9122-3a7bed583cba | Maiale e mele in padella | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| dddddddd-0000-0000-0000-000000000001 | Insalata mista | contorno | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| e1111111-0000-0000-0000-000000000004 | Lenticchie in umido con carote | primo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| e2222222-0000-0000-0000-000000000004 | Petto di tacchino con cavolo | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| e61a45ed-8bab-4bfb-a367-c6fe0f635e8d | Sardine gratinate veloci | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| eb83768a-b432-4e0b-a924-cb68c857d1ac | Caponata leggera | contorno | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| ecddb9b8-6aaf-44de-aebc-fee009e7a509 | Lenticchie e spinaci in padella | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| f2000001-0000-0000-0000-000000000003 | Tonno con fagioli | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| f3000001-0000-0000-0000-000000000001 | Carciofi trifolati | contorno | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| f3000001-0000-0000-0000-000000000002 | Funghi trifolati | contorno | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| f3000001-0000-0000-0000-000000000003 | Cavolo saltato | contorno | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| f3000001-0000-0000-0000-000000000004 | Zucca al forno | contorno | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| f3000001-0000-0000-0000-000000000005 | Cipolle stufate | contorno | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| f3000001-0000-0000-0000-000000000006 | Patate al forno | contorno | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| fdc0cd6b-53f1-4fb0-966f-8728c33fa23b | Frittata di spinaci e cipolla | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| fe51cad8-5beb-4cfc-8a69-12974154ddc7 | Uova e broccoli in padella | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |
| ffaeafc7-a2fa-4d78-8ca9-93c8ec7a4c1a | Merluzzo e pomodorini in padella | secondo | Sale/salt citato nei passi senza alimento sale nella ricetta;valutare acqua salata/scartata. | da controllare |

## Problemi già registrati nei DA-FARE


### generatore-py/DA-FARE.md

# Da fare — generatore Python

- Blocco 3b concluso: 108 casi Python sulla 2F; 34 profili PASSANO sui tre semi, P07 e P34 IMPOSSIBILI con minimo dimostrato sui tre semi, zero FALLISCE ed errori. Varietà settimanale e giornaliera, media calorica ±3%, suggerimento al 100%. Risultati banco/risultati/2026-11-04-1744; massimo piani 4,007605 s, impossibili con spiegazione 27,158072 s. Confronto e prove J1–J5 nel resoconto del blocco 3b.

- Esito storico del blocco 4: 108 casi Python sulla 2F, tutti i 36 profili PASSANO, zero impossibili e zero FALLISCE; sei conflitti temporanei con minimo dimostrato. Confronto con i 108 casi vecchi in generatore-py/confronto. Risultati Python banco/risultati/2026-11-03-2204, massimo 7,490907 s.

- Esito storico del blocco 3: 108 casi sulla 2F, 35 profili PASSANO, P17 IMPOSSIBILE sui tre semi, zero FALLISCE; H1–H6 verificati. Risultati definitivi in banco/risultati/2026-11-03-2055; massimo 7,563215 s.
- La parte A ha allineato il solo campo testuale unita (mazzo → pezzi); peso_pezzo_g di rape_it resta 300, diverso da rapa_it=150, e va riesaminato nell’unificazione dei doppioni, senza cambiarlo ora.
- formato v2: documentare l'olio adattabile (decisione del 30 ottobre 2026)
- Minimo 0,5 provvisorio: manca la fonte. Nessuna fonte inventata; sostituire solo dopo approvazione.

- Primo arresto H6: superato dalla revisione quote CREA 2018 (commit 13e53c5); non cambiare le regole per aggirare eventuali nuove impossibilità.
- Catalogo 2F: farina_ceci_it non ha categoria legumi. La preferenza/esclusione per categoria non la intercetta; il gruppo proteico della Farinata resta legumi. Da rivedere nel catalogo, senza correzioni in questo blocco.

- Formaggi nella 2F: 12 primi/secondi con ancora di formaggio, 3 con ruolo proteina_principale; nel perimetro italiano 5 e 1. Quattro principali italiani con ancora di formaggio non sono utilizzabili come principale proteica con i modelli congelati. Da riesaminare nel catalogo, senza cambiare ruoli in questo blocco.

## Problemi risolti durante la costruzione

- Blocco 1: avvio pytest dalla cartella corretta, suggerimento CP-SAT completo, ambiente ripulito da __CF_USER_TEXT_ENCODING e vero INFEASIBLE senza candidati obbligatori. Nessun test allentato.
- Blocco 2: chiarimenti ricevuti su olio, pranzi trasportabili e avanzi entro due giorni, registrati in decisioni-blocco-2.md. File del giudice invariati.
- Prestazioni del blocco 2: dopo la prova da 20,015 s, Matteo ha autorizzato un suggerimento deterministico senza fissare variabili o ridurre candidati. Risolto mantenendo un unico modello settimanale; massimo finale 1,417832042 s.
- OR-Tools domain non gestiva l'indice negativo come una lista Python: conversione esplicita in lista nel solo suggerimento, senza modificare il modello.
- generatore-py/dati era ignorata dalla regola dati/ esistente: classificazione.json incluso esplicitamente nel commit, senza cambiare .gitignore.


## Blocco A-B — STOP R4, 4 novembre 2026

Prima di procedere occorre una decisione di Matteo sulla non coincidenza fra fonte OMS e soglie di zuccheri liberi (media <10%, giorno <=12%), sale (media <=5 g, giorno <=6 g) e saturi (media <=10%, giorno <=12%). La fonte Healthy diet indica zuccheri liberi <10% dell'energia giornaliera, sale <5 g/giorno, saturi <=10% dell'energia. Occorre inoltre risolvere la classificazione al Livello 2 con fonte ufficiale di vincoli interni (calorie ±10%, olio 15/37 g, health_score >=6, occasionali). Dettagli e proposta non applicata in resoconti/blocco-AB.md. Nessuna modifica a banco, generatore o database.


### banco/da-fare.md

# Da fare sul catalogo

- Green bean casserole leggera (Ringraziamento), dish_id `b6000002-0000-0000-0000-000000000010`: ingredienti con germogli di soia al posto dei fagiolini, da correggere; piatto non del mercato italiano

- rape_it e rapa_it sono doppioni (stessi valori): da unire come in f4-gemelli.js.
- Rape saltate, Rape e finocchi, Orzo con rape hanno passi di 1-2 righe generiche: violano la regola 6 del CLAUDE.md, da riscrivere.
- Mancano le cime di rapa vere, cucina di casa italiana: alimento da aggiungere con valori CREA.


## Problemi nuovi da registrare

- Attrezzi:schermata solo in mockup,nessun salvataggio/API;non confondere utensili Cook con scelte possesso.
- APIallenamenti ammette array illimitato e duplicati;nessun massimo globale del fabbisogno.
- DerivaPastiCasa non applica l’almeno1cena che la UIrichiede;JS poi rimpiazza[]con7giorni,cambiando la scelta dichiarata.
- Banco attuale fissa household_size1 e riduce i pranzi fuori a feriali;non rappresenta tutto il calendario dell’app.
- Stagionalità:codice170000(Cipolle)ha commentoCorn e mesi7–11;verificare prima dell’uso come preferenza.
- Calcolo degli zuccheri liberi dei prodotti composti richiede ingredienti o dato attendibile;gli zuccheri totali non sono sempre liberi.
- FonteUSDA su food_iditaliani spesso non include codice né stato preciso;da ricostruire prima dei micronutrienti.
- Pepe nero:foods.source dichiaraFDC171331,ma quel codiceUSDAèSpices,poultry seasoning;il pepe nero èFDC170931.Non copiare micronutrienti del codice errato.
- Salvia e maggiorana dichiarate fresche hanno macro vicini a spezie secche:verificare lo stato;non trasformare una corrispondenza numerica in identità certa.
