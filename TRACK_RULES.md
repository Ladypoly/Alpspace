# Regelwerk für neue Strecken

Gilt für jede neue Strecke und für jede Änderung an einer bestehenden. Wer eine Strecke baut, Mensch oder Agent, liest das hier
zuerst und arbeitet am Ende die Prüfliste ab. Wer nur etwas ändert, beginnt bei [Abschnitt 19](#19-bestehende-strecken-ändern).

Die Zeichnungen sind maßstäblich, wo es dransteht oder Maße eingetragen sind. Sie entstehen aus den Zahlen hier mit
`tools/track_rules_draw.py`: Wer eine Zahl ändert, ändert sie auch dort und zeichnet neu.

Jede Regel trägt eines von drei Zeichen:

- **[Muss]**: feste Grenze durch Technik oder Vorgabe. Keine Ausnahme ohne Ja des Auftraggebers.
- **[Ziel]**: Richtwert. Abweichen ist erlaubt, wenn der Plan sagt, warum.
- **[Offen]**: noch nicht im Spiel getestet. Erst an einer kleinen Stelle ausprobieren, dann den Wert hier eintragen.

`z` ist der Weg den Berg hinunter in Metern, `u` der Abstand zur Mittellinie.

## 1. Grundsatz

**Der Schnee ist die Attraktion, nicht das, was daneben steht.** Zuerst muss die nackte Form Spaß machen: ohne Deko, ohne
Texturen, nur Boden, Kurven und Kanten. Erst danach kommt das Aussehen.

1. Alle 25 bis 35 m ändert sich etwas: Neigung, Richtung, Breite, Kante, Schiene oder Weg. **[Ziel]**
2. Nie mehr als 150 m ohne eine Änderung. **[Ziel]**
3. Niemand kommt weit, indem er geradeaus fährt. **[Muss]**
4. Was mehr Können braucht, bringt auch mehr: Tempo, Boost, Kisten oder Punkte. **[Muss]**
5. Auf jede harte Stelle folgt eine ruhige, auf jede enge eine weite. **[Ziel]**

## 2. Idee und Geschichte

- Jede Strecke ist ein eigener Ort mit **einer** Idee, die man in einem Satz sagen kann. **[Muss]**
- Sie erzählt ohne Worte eine Geschichte: Anfang, etwas geht schief oder wächst, Wendung, Schluss. **[Muss]**
- Sie hat 8 bis 12 Abschnitte. Jeder hat eine eigene Bodenform, eine eigene Aufgabe und einen eigenen Anblick. Kein Abschnitt
  wiederholt einen anderen, auch nicht von einem anderen Berg. **[Muss]**
- Etwas vom Anfang kommt später verändert wieder. **[Ziel]**
- Die Idee bestimmt die Fahrform. In einer gefrorenen See fährt man **in** den Wellen, nicht an ihnen vorbei. **[Muss]**
- Eigene Berge, eigene Namen. **[Muss]**

**Vorbilder**

Die Strecken der SSX-Reihe sind ausdrücklich als Inspiration erlaubt: anschauen, verstehen, warum eine Stelle Spaß macht, und
daraus etwas Eigenes bauen.

| Erlaubt | Nicht erlaubt |
| --- | --- |
| Tempo, Rhythmus und Aufbau einer Strecke studieren und daraus lernen | einen ganzen Streckenverlauf nachbauen |
| Ein kurzes Stück als Vorlage nehmen: eine Kurve, eine Schienenkette, eine Engstelle, einen Sprung mit Landung | mehrere Stücke in derselben Reihenfolge wie im Vorbild |
| Verhältnisse übernehmen, etwa Breite zu Höhe oder wie lang ein Trichter ist | Modelle, Texturen, Geländedaten oder Koordinaten aus Spieldateien übernehmen oder nachzeichnen |
| Die Grundidee eines Ortes neu denken, etwa „Rennen durch eine Stadt“ | Namen, Marken, Schilder, Figuren, Musik |

- Ein kurzes Stück heißt: ein einzelnes Element, höchstens etwa 150 m oder 5 s Fahrt. **[Ziel]**
- Wir bauen es immer selbst, mit eigenen Maßen, eigener Umgebung und einer neuen Aufgabe in unserer Geschichte. Danach muss es in
  mindestens drei Dingen anders sein, etwa Radius, Gefälle, Ausgang, Belohnung oder Umgebung. **[Muss]**
- Höchstens zwei solche Stücke je Strecke, nie direkt hintereinander. **[Ziel]**
- Der Plan nennt jedes Vorbild und was wir daran ändern. **[Muss]**
- Dateien und Bilder aus den Spielen kommen nie ins Projekt, ins Git oder in einen Upload. **[Muss]**

## 3. Maße und Verlauf

| | Wert | |
| --- | --- | --- |
| Länge | 4.500 bis 6.000 m | [Ziel] |
| Fahrzeit für gute Fahrer | 3 bis 4 Minuten | [Ziel] |
| Höhenunterschied | etwa 2.000 m | [Ziel] |
| Tiefster erreichbarer Punkt | nie unter -2.600 m, gemessen von der Hütte | [Muss] |
| Neigung im Schnitt | 19 bis 22° | [Ziel] |
| Richtungswechsel | mindestens 50° auf 100 m | [Ziel] |
| Neigungswechsel | mindestens 10 je km | [Ziel] |

- **Umriss:** Von oben sieht jede Strecke anders aus. Das Band wird enger und weiter, um mindestens 30 %. **[Ziel]**
- **Abstand zu sich selbst:** Macht die Strecke eine Kehre, bleiben zwischen den Mittellinien mindestens 200 m. Das Band wird
  dort schmaler, damit sich die Berghänge nicht schneiden. **[Muss]**
- **Dreiteilung:** Der erste Teil bringt die Idee bei, der zweite steigert sie, der dritte verbindet alles zum Finale. **[Ziel]**

## 4. Kurven

![Zwei Strecken von oben: oben zu gerade, darunter mit Kehren und schnellem Links-rechts](docs/track_rules/umriss.png)

- Etwa 6 bis 8 Kurven je km, in ungleichen Abständen zwischen 120 und 600 m. Kein Abstand kommt zweimal hintereinander vor. **[Ziel]**
- Starke und schwache Kurven wechseln sich ab. Nicht jede hat 100°. **[Ziel]**
- Jede Strecke hat mindestens eine Kehre ab 140° und ein schnelles Links-rechts. **[Ziel]**
- Jede Kurve ab 80° bekommt außen eine Wand, die trägt. Eine flache Kurve ohne Wand ist ab 80° ein Fehler. **[Muss]**
- Kurvenradius ohne Steilwand: mindestens 100 m. Alles Engere braucht eine Steilwand nach Abschnitt 5. **[Muss]**
- Vor einer Kurve ab 80° liegt keine Kante, über die man blind in die Wand fliegt. **[Muss]**

## 5. Steilwandkurven

Sie sind ein Hauptmerkmal, keine Verzierung: **eng, hoch und oben lohnend.**

**Wie viele:** mindestens 4 je Strecke, mindestens eine davon als großes Highlight. Jede sieht anders aus und fährt sich anders. **[Ziel]**

| Art | Radius | Höhe der Fahrwand | Steilste Stelle | Wozu |
| --- | --- | --- | --- | --- |
| Einstieg | 50 bis 60 m | 11 bis 13 m | 65 bis 70° | lernen, dass die Wand trägt |
| Normal | 35 bis 45 m | 15 bis 18 m | 74 bis 80° | Fluss und Überholen |
| Groß | 28 bis 35 m | 18 bis 23 m | 80 bis 86° | das Highlight |

![Drei Steilwandkurven von oben im gleichen Maßstab](docs/track_rules/steilwand_radien.png)

Radius: gemessen an der Mittellinie. Mit dem echten Board an Testwänden gefahren: 28 bis 45 m Radius, bis 86°, ohne Boost (19 m/s) und
mit Boost (32 m/s), ohne Abheben und ohne Sturz. Im Headset sind die Werte noch **[Offen]**.

**Form**

![Querschnitt einer Steilwandkurve mit den drei Zonen](docs/track_rules/steilwand_querschnitt.png)

- Der Querschnitt ist ein durchgehender Bogen ohne Knick: flacher Boden, runder Fuß mit etwa 14 m Radius bis 58°, darüber eine Fläche,
  die auf 12 m bis zur steilsten Stelle weiter aufsteht. **[Muss]**
- Der flache Boden in der Kurve ist nur 8 bis 12 m breit. Ist er breiter, fährt niemand hoch. **[Ziel]**
- Ein- und Auslauf je 50 bis 70 m, in denen die Wand wächst und wieder verschwindet. Nie eine stumpfe Kante. **[Muss]**
- **Höchstens 86° befahrbar.** Steiler ist nicht getestet, Überhänge spürt das Board nicht. **[Muss]**
- Ohne Boost kommt man etwa 11 m hoch, mit Boost 14 bis 18 m. Danach richten sich Kisten und Lichter. **[Muss]**
- Alles über der Fahrwand ist Krone: Welle, Eislippe, Fels, Dach. Sie neigt sich **nach innen**, damit niemand hinausfliegt. **[Muss]**
- Zwischen Fahrlinie und Krone bleiben mindestens 4 m Luft über dem Kopf. **[Ziel]**

**Oben muss es sich lohnen**

Die Wand hat drei Zonen:

| Zone | Was dort liegt | Für wen |
| --- | --- | --- |
| Unten, erstes Drittel | nichts. Man kommt sicher herum | Anfänger, volle Gruppen |
| Mitte | Pfeile, saubere Linie, etwas mehr Tempo | alle |
| **Oben, letztes Drittel** | **Boost-Lichter in einer Reihe, dazu 2 bis 3 Kisten am höchsten Punkt** | wer schnell ist und sich traut |

- Boost-Lichter liegen alle 8 bis 10 m auf einer Linie, die man in einem Zug fahren kann. Eine volle Reihe füllt etwa ein Drittel
  der Anzeige. **[Offen]**
- Kisten hängen quer zur Fahrt übereinander, die höchste ganz oben. **[Ziel]**
- Wer die obere Linie sauber fährt, ist am Ende der Kurve **0,5 bis 1,5 s schneller** als unten, obwohl der Weg länger ist. Ohne
  diesen Vorteil gilt die Kurve als nicht fertig. **[Ziel]**
- Wer oben zu langsam wird, rutscht weich nach unten und verliert Zeit, stürzt aber nicht. **[Muss]**
- Die Lichter oben sind für jeden Fahrer einzeln da. Der Erste nimmt sie den anderen nicht weg. **[Ziel]**
- Von oben gibt es einen eigenen Ausgang: eine Schiene, eine höhere Linie oder eine Abkürzung. Bei mindestens jeder zweiten
  Wand. **[Ziel]**

**Lesbarkeit:** Pfeile auf der Wand in der Farbe der Strecke, 40 bis 60 m vor der Kurve beginnend. Die Lichter oben sieht man schon vor
der Kurve, damit man sich rechtzeitig für hoch oder tief entscheidet. **[Muss]**

**Platz:** Sechs Fahrer nebeneinander kommen durch, ohne dass jemand gegen die Krone gedrückt wird. **[Muss]**

**Rennregeln:** Die ganze Wand bis zur Krone zählt zur Strecke. Sonst holt das Spiel Fahrer zurück, die nur hoch fahren. Tore in
der Kurve sind so breit, dass die hohe Linie hindurchgeht. **[Muss]**

## 6. Neigung

![Gefälle in Stufen von der Seite](docs/track_rules/neigung_stufen.png)

- In Stufen, nicht gleichmäßig: 80 bis 150 m mit 10 bis 14°, dann 40 bis 80 m mit 30 bis 38°. **[Ziel]**
- Die Übergänge sind runde Kuppen aus Schnee. Man sieht die Kante und dahinter Luft. **[Ziel]**
- Nirgends länger als 150 m unter 9°. Langsam sein ist langweilig. **[Muss]**
- Keine Mulden quer zur Fahrt, in denen ein langsamer Fahrer hängen bleibt, auch nicht 40 m neben der Linie. **[Muss]**

## 7. Breite, Rinnen und Engstellen

- Die Hauptlinie ist meist 30 bis 40 m breit. Der Tiefschnee daneben bleibt befahrbar. **[Ziel]**
- Mindestens 35 % der Strecke ist Rinne mit Schnee auf beiden Seiten, 5 bis 10 m hoch. Sie schwingt alle 60 bis 90 m zur Seite. **[Ziel]**
- Kein leeres Feld: Wo es weit ist, gibt es Wellen, Rücken oder mehrere Wege. **[Muss]**

![Engstelle von oben mit Trichter, Enge, Weite und Umweg](docs/track_rules/engstelle.png)

**Engstellen** sind Pflicht, nicht Beiwerk. Unsere bisherigen Strecken sind mit 64 m im Schnitt und 27 m an der engsten Stelle zu weit.

- 4 bis 6 echte Engstellen je Strecke, an der engsten Stelle **6 bis 12 m** breit und 20 bis 60 m lang. **[Ziel, Werte Offen]**
- Davor läuft die Strecke über 40 bis 60 m wie ein Trichter zu, danach geht sie sofort weit auf. **[Ziel]**
- Jede ist anders: Spalt im Eis, Gasse, Grat mit Abgrund, Tunnel. Sie gehört zur Geschichte der Strecke. **[Muss]**
- Die Wände sind aus Schnee oder Eis und tragen. Wer seitlich hinkommt, fährt hoch, statt hart zu stoppen. **[Muss]**
- Immer ein zweiter Weg außen herum. Durch die Enge ist es schneller und riskanter, dort liegen Boost oder Kisten. **[Muss]**
- Man sieht die Öffnung mindestens 3 s vorher. In der Enge steht kein Hindernis, und dahinter liegt keine blinde Kante. **[Muss]**
- Kein Rücksetzpunkt und kein Tor in der engsten Stelle. **[Muss]**

## 8. Wege und Gabelungen

![Drei Wege mit eigenem Charakter zwischen zwei Toren](docs/track_rules/wege.png)

- Überall zwei bis drei Wege. Jeder erreicht das Ziel. Keine Sackgasse. **[Muss]**
- Jeder Weg hat einen Charakter: sicher, schnell oder trickreich. Farbe **und** Form zeigen ihn. **[Muss]**
- Alle Abzweige sieht man mindestens 2,5 s vorher. **[Muss]**
- Ohne Boost liegen die Wege höchstens etwa 4,5 s auseinander, bei langen Strecken höchstens 3,5 % der Fahrzeit. **[Ziel]**
- Mindestens drei echte Teilungen. Vor dem Ziel treffen sich alle Wege. **[Muss]**
- Mindestens ein versteckter Weg, den man erst beim zweiten Mal findet. **[Ziel]**

## 9. Sprünge

![Sprung mit Landehang entlang der Flugbahn](docs/track_rules/sprung.png)

- Mindestens 7 Sprünge je km, meist unter 1,3 s in der Luft. Nie mehr als 400 m ohne Sprung. **[Ziel]**
- Rampen und Schanzen werfen nicht höher und nicht weiter als auf den heutigen Strecken. Höher kommt man nur mit einem gehaltenen Sprung
  von glattem Schnee. **[Muss]**
- Zwei bis drei Kanten je Strecke werfen auch den, der nichts drückt. **[Ziel]**
- Die Landung fällt ab wie die Flugbahn. Aufprall höchstens 17 m/s ohne Boost, 28 m/s mit Boost. **[Muss]**
- Wo man landet, steht nichts Hartes, auch nicht 25 m daneben. **[Muss]**
- Die Landung ist zu sehen, oder zwei hohe Lichter zeigen sie an. **[Muss]**
- Kein Sprung führt direkt in eine Steilwand, außer er landet sauber auf ihr. **[Muss]**
- **Platz für Über-Tricks:** Sie dauern 1,1 bis 1,7 s. Auf jedes Drittel der Strecke kommen darum mindestens zwei Sprünge ab 1,5 s, die
  jeder erreicht und die weich landen, innerhalb der Weiten von heute. **[Offen]**

## 10. Schienen

- Etwa 4 je km, wo sie zum Ort passen, die Hälfte davon in Ketten: Die nächste beginnt 20 bis 50 m nach der letzten. **[Ziel]**
- Der Anfang liegt auf der Linie und ist aus Schnee erreichbar. Steigung höchstens 14°, Gefälle höchstens 50°. **[Muss]**
- Enden sind geschlossen, nie offene Röhren. **[Muss]**
- Auch Dachfirste, Eiskanten und Wellenkämme lassen sich grinden, wenn man daraufspringt. Die Schiene liegt höchstens 0,3 m neben der
  sichtbaren Kante. **[Muss]**
- Jede führt irgendwohin: in einen Sprung, eine neue Richtung oder zu Kisten. **[Ziel]**

## 11. Boost, Kisten und Action Trigger

- **Belohnung liegt dort, wo es schwer ist:** oben in Steilwänden, am Ende von Schienen, auf dem riskanten Weg. Nie einfach auf der
  leichten Linie. **[Muss]**
- Zusätzlich liegt etwa alle 400 bis 600 m eine normale Kistenreihe, die jeder erreicht. Wer zurückliegt, muss aufholen können. **[Ziel]**
- Kisten sieht man mindestens 60 m vorher. Nichts verdeckt sie. **[Muss]**
- Nach einem Boost folgt Platz: 80 m ohne enge Kurve, oder eine Steilwand, die trägt. Mit Boost lenkt man nur halb so stark. **[Muss]**
- 3 bis 5 Action Trigger je Strecke. Sie verändern die Fahrt für alle und behindern auch, sind aber immer fair zu umfahren. **[Ziel]**
- Effekte bleiben klein: Pulverschnee und kleine Funken. Kein Blitzen, kein Schnee über den ganzen Bildschirm. **[Muss]**
- First Thaw bleibt ohne Trigger. **[Muss]**

**Verstecke für Designs**

- Drei Fundstellen je Strecke, in drei verschiedenen Abschnitten: eine leichte, eine schwere, eine, die erst nach den ersten beiden
  erscheint. **[Ziel]**
- Dazu **ein besonderes Board je Strecke**, das zu ihrer Geschichte passt. Es erscheint erst, wenn man alle normalen Fundstellen dieser
  Strecke hat, dazu Gold im Rennen und Gold in Tricks. Es bekommt das spektakulärste Versteck der Strecke. **[Muss]**
- First Thaw hat kein Rennen und keine Trickwertung. Dort erscheint das besondere Board, wenn alle drei Designs gefunden sind und eine
  saubere Abfahrt gelungen ist: von der Hütte bis zum See in einem Zug, ohne Sturz und ohne Zurücksetzen, mit mindestens fünf
  gelandeten Sprüngen von Felsen. **[Muss]**
- First Thaw ist eine wilde Tiefschneeabfahrt ohne Wege: keine Linien, keine Markierungen, keine angelegten Rinnen oder Sprungreihen.
  Der ganze Hang ist fahrbar, Felsen stehen dort, wo der Berg sie hätte. **[Muss]**
- Jede liegt an einem Ort, der zur Geschichte gehört und den man beim normalen Fahren übersieht, aber nicht zufällig finden muss: ein
  Lichtschein, eine Spur oder ein Loch im Zaun weist hin. **[Muss]**
- Ohne Boost erreichbar, außer der Plan sagt es anders. Im Rennen kostet der Abstecher Zeit, bringt aber niemanden in eine Sackgasse. **[Muss]**
- Der Fund ist aus der Fahrt heraus einzusammeln, ohne anzuhalten. **[Ziel]**

## 12. Untergrund und Hindernisse

- Überwiegend Schnee. Eis nur stellenweise, höchstens etwa 10 % der Hauptlinie. **[Ziel]**
- Fels, Holz und Metall bremsen und sprühen Funken. Auf der Hauptlinie liegen sie nur, wenn es Absicht ist. **[Muss]**
- Bodenlose Spalten haben Schnee dazwischen, damit auch Langsame hinüberkommen. **[Muss]**

### Hindernisse: Durch nichts fährt man einfach hindurch

Was fest aussieht, ist auch fest. Alles, was ein Board erreichen kann, hat einen Collider und kostet Tempo. **[Muss]**

| Art | Beispiele | Was beim Dagegenfahren passiert |
| --- | --- | --- |
| **Fest** | Felsen, Baumstämme, Häuser, Masten, Fahrzeuge, dicke Eiszapfen | Streifen lenkt ab und bremst etwas. Frontal ist es ein Sturz. |
| **Gibt nach** | Zäune, Netze, Schilder, Kisten, Fässer, Schneemänner, dünne Bäume | Fällt um oder bricht. Man fährt weiter, verliert aber etwa 20 bis 40 % Tempo. [Offen] |
| **Weich** | Schneehaufen, Büsche, Äste, Planen, Strohballen | Staubt oder raschelt und bremst etwa 10 bis 20 %. [Offen] |

- Jeder Treffer ist zu merken: Ton, Vibration und etwas Schnee oder Splitter. **[Muss]**
- Ohne Collider bleiben nur flache Zeichen im Schnee, Licht, Nebel, Tore, Sammelsachen und alles, was höher hängt als der höchste
  Sprung an dieser Stelle reicht. **[Muss]**
- Der Collider folgt der sichtbaren Form, höchstens 0,3 m daneben: keine unsichtbaren Wände, keine zu dicken Kästen. **[Muss]**
- Bäume haben einen Collider am Stamm. Die Äste bremsen nur. **[Muss]**
- Auch was erst später erscheint oder sich bewegt, ist fest: Lawinenbrocken, Züge, umgestürzte Bäume. **[Muss]**
- Einfache Körper statt genauer Netze: Kapsel für Stämme und Masten, wenige Kästen für Häuser und Fahrzeuge. **[Ziel]**
- Ein Treffer hält niemanden fest. Nach spätestens 2 s rollt man wieder. **[Muss]**

## 13. Fairness und mehrere Fahrer

- Niemand bleibt stecken: Anfänger, sehr langsame Fahrer und zufällig abgesetzte Testfahrer kommen alle ins Ziel. **[Muss]**
- Kein unvermeidbarer Sturz, kein Hindernis hinter einer Kuppe. **[Muss]**
- Sechs Fahrer passen überall nebeneinander, auch durch Engstellen mit ihrem Umweg. Es gibt aber keine Obergrenze für Mitfahrer. **[Muss]**
- 14 bis 26 Tore. Jedes getroffene Tor bringt 2 Sekunden. Sie stehen dort, wo alle Wege zusammenkommen. In Tricks und Freeride sind
  sie unsichtbar. **[Muss]**
- Etwa alle 130 m ein Rücksetzpunkt, nie in einer Steilwand, in der Luft oder vor einem Hindernis. **[Muss]**

### Abkürzungen und Schummeln

Eine **Abkürzung** ist geplant: Sie ist schwer, für alle offen und steht im Plan. Alles andere ist **Schummeln** und wird verhindert.

- Geplante Abkürzungen sparen höchstens 2 s je Stelle und 5 s je Lauf. Wer dort einen Fehler macht, verliert mehr, als er
  gewonnen hätte. **[Ziel, Werte Offen]**
- Im Rennen lässt sich nicht über die Seiten abkürzen. **[Muss]**
- **Zuerst hält die Form:** Hohe Wände, Fels, Wald oder Abgrund stehen dort, wo sich Schneiden lohnt, vor allem auf der Innenseite von
  Kurven und zwischen den Armen einer Kehre. Zurücksetzen ist nur das letzte Mittel. **[Muss]**
- Wer länger als 3 s neben der Strecke fährt, kommt dorthin zurück, wo er sie verlassen hat. Nie weiter vorn. **[Muss]**
- Zurücksetzen bringt nie Zeit, Tempo oder Boost. **[Muss]**
- Auch mit gehaltenem Sprung, vollem Boost und von jeder Rampe kommt niemand über eine Wand auf einen späteren Teil. **[Muss]**
- Auf jedem Weg liegen die Tore so, dass kein Tor mit einem Umweg mehrfach zählt oder ganz ausgelassen schneller ist. **[Muss]**
- Geprüft wird mit Absicht: Ein Testfahrer versucht an jeder Kurve, innen zu schneiden, über den Rand zu springen und durch jede
  Lücke zu kommen. Keine Fahrt neben der Linie ist schneller als die beste erlaubte Linie. **[Muss]**

## 14. Orientierung

- Freie Sicht auf den Weg im Schnitt etwa 40 m, dazu mindestens zwei weite Ausblicke. **[Ziel]**
- Jede Strecke hat eine eigene Zeichenfarbe und Zeichenform. Farbe steht nie allein. **[Muss]**
- Etwa alle 500 m ein Wahrzeichen, an dem man erkennt, wo man ist. **[Ziel]**
- Dinge stehen meist 6 bis 8 m neben der Linie, damit das Tempo spürbar wird. Nichts Hartes steht auf ihr. **[Ziel]**

## 15. Aussehen

- Alles richtig modelliert. Keine Grundkörper, kein Low-Poly-Look. Schilder sind aus einem Stück geformt. **[Muss]**
- Keine zwei Flächen am selben Ort, auch nicht bei Spuren und Zeichen im Schnee. Keine Lücken, nichts schwebt. **[Muss]**
- Der sichtbare Schnee und die Kollision stimmen überein. **[Muss]**
- Eigener Himmel, eigenes Licht, eigene Farben. Der Horizont ist nie abgeschnitten. **[Muss]**
- Keine groben fernen Berge und kein sichtbares Ende der Welt. **[Muss]**
- Bewegung im Hintergrund läuft im Vertex-Shader. **[Ziel]**

## 16. Technik für Quest 2

| | Grenze | |
| --- | --- | --- |
| Dreiecke je Blick | höchstens 120.000, besser 90.000 | [Muss] |
| Zeichenaufrufe je Blick | höchstens 80, besser 60 | [Muss] |
| Licht | alles gebacken, keine Echtzeitlichter und keine Echtzeitschatten | [Muss] |
| Kursdatei zum Laden | bis etwa 300 MB, kleiner ist besser | [Ziel] |
| Stücke entlang der Strecke | 100 bis 300 m, jedes mit einfacher Fernfassung | [Muss] |

- Steilwände und Kurven helfen beim Sparen: Sie verdecken, was dahinter liegt. Sichtlinien darum bewusst kurz planen. **[Ziel]**
- Eine Steilwandkrone ersetzt vorhandene Kulisse an dieser Stelle und kommt nicht obendrauf. **[Ziel]**
- Die Strecke wird gerade gebaut und getestet und danach mit `bend.json` gebogen. Boxen, Lampen, Tore und Schienen müssen mitgebogen
  sein, aber nichts zweimal. **[Muss]**
- Steilwandkurven nach dem Biegen **noch einmal** testen, denn erst dann wirkt die Fliehkraft. **[Muss]**
- Bilder so aufnehmen, wie die Quest sie zeigt (`QualitySettings.lodBias = 1`). **[Muss]**

## 17. Komfort in VR

- Der Blick bleibt gerade, auch in der Steilwand. Nur das Board kippt. **[Muss]**
- Schnelle Links-rechts-Folgen höchstens drei hintereinander, danach mindestens 3 s Ruhe. **[Ziel]**
- Jede Linie ist im Sitzen und mit einer Hand fahrbar, in 2D ebenso wie in VR. **[Muss]**
- Keine rasch wechselnden Hell-dunkel-Streifen, etwa durch Säulen oder Dächer. **[Muss]**

## 18. Ablauf

1. **Plan, eine Seite:** Idee, Geschichte, Abschnitte, Wege, Steilwandkurven mit Radius und Höhe, Belohnungen, Budget.
2. **Skizze:** Verlauf von oben und die großen Kurven in 3D. Zeigen und auf ein Ja warten.
3. **Nackte Form:** nur Schnee, mit allen Prüfungen von `tools/slopes/slopelib.py` ohne Fehler. Alle Testfahrer kommen auf allen Wegen an.
4. **Probefahrt im Spiel:** erst eine Steilwand allein, dann die ganze Strecke ohne Deko. Macht sie hier keinen Spaß, zurück zu 3.
5. **Aussehen:** mindestens drei Runden. Bilder aus Fahrersicht alle 250 m, das Schlechteste zuerst verbessern.
6. **Biegen, dann Entwurfslicht.** Das Licht nur mit Ja des Auftraggebers und erst, wenn sich nichts mehr bewegt.
7. **Kursdaten:** Tore, Rücksetzpunkte, Glocken, Kisten, Schienen, Trigger, Medaillen, rote Linie auf dem Tisch.
8. **Prüfliste unten abarbeiten**, Bilder zeigen, dann hochladen.

## 19. Bestehende Strecken ändern

**Grundsatz:** Erst feststellen, was die Änderung mitzieht, dann ändern. Alles in einem Durchgang, danach einmal prüfen. Was schon
gut ist, bleibt stehen: ändern, nicht neu erzeugen.

### Wie groß ist die Änderung?

| Stufe | Beispiel | Ja des Auftraggebers | Neues Licht |
| --- | --- | --- | --- |
| Klein | Kiste, Tor, Schild oder Glocke versetzen, Fehler im Schnee schließen | nein | nein |
| Mittel | Kante, Schiene oder Weg dazu, eine Wand steiler, ein Haus versetzen | Bilder vorher und nachher zeigen | meist ja, an dieser Stelle fällt es sonst auf |
| Groß | anderer Verlauf, andere Länge, neue Steilwandkurven, neuer Abschnitt | **vorher**, mit Skizze | immer |

Jedes neue Licht braucht ein eigenes Ja. Bis zum endgültigen Licht nur Entwurfsqualität. **[Muss]**

### Was zieht was mit?

| Geändert | Muss mit geprüft oder neu gemacht werden |
| --- | --- |
| Nur Aussehen | doppelte Flächen, Lücken, Budget, Bilder aus Fahrersicht |
| Form des Schnees | Kollision, Zeichen und Spuren im Schnee, Kanten zum Grinden, Schienenanfänge, Höhe von Kisten und Toren, schneefreie Stellen (`Ride/bare.json`), Testfahrer auf allen Wegen |
| Verlauf oder Biegung (`bend.json`) | alles aus der Zeile darüber, dazu Glocken, Lampen (`lamps.json`), Schilder (`signs.json`), Bewegtes (`movers.json`), Action Trigger (`acts.json`), Steilwände, rote Linie auf dem Tisch, Licht |
| Länge oder Tempo | Rücksetzpunkte, Schrittmacher (`Ride/pace_*.json`), Medaillenzeiten (`page/src/tricks.ts`), Abstand der Kisten, Aufholhilfe |
| Start | Startplätze (`Ride/homes.json`), Ausstieg der Gondel, erste Kistenreihe |
| Kisten | `Ride/items.json`: Sicht aus 60 m, nichts verdeckt sie, nicht im Boden |
| Tore | Alle Wege führen hindurch, Fahnen in Tricks und Freeride unsichtbar, Medaillenzeiten |
| Sprung | Landung für langsam, schnell und Boost, 25 m Freiraum, Fundstellen in der Nähe |
| Fundstellen | noch erreichbar, Bild in der Sammlung stimmt noch |

### Ablauf

1. **Vorher festhalten:** Bilder aus Fahrersicht an der Stelle, Fahrzeit und Sprungweiten, Dreiecke und Aufrufe. Alte Dateien beiseitelegen.
2. **In der geraden Strecke ändern**, nicht in der gebogenen Fassung. Gebogen wird am Ende, und nichts zweimal. **[Muss]**
3. **Prüfen:** Testfahrer auf allen Wegen ab 300 m vor der Stelle bis 300 m dahinter, bei großen Änderungen die ganze Strecke.
4. **Kursdaten neu:** nur diesen Berg, `RideBuild.One` mit seinem Namen. Alle anderen bleiben unberührt.
5. **Licht**, falls nötig und erlaubt, erst wenn sich nichts mehr bewegt.
6. **Vergleichen:** gleiche Bilder, gleiche Messwerte. Fahrzeit mehr als 3 s anders heißt neue Medaillenzeiten. **[Ziel]**
7. **Packen und hochladen:** erst das Paket des Berges, dann Szene und Seite zusammen. **[Muss]**

### Was sich beim Ändern nicht verschlechtern darf

- Kein Sprung über eine Rampe oder Schanze geht höher oder weiter als vorher. **[Muss]**
- Keine Abkürzung entsteht, kein Weg wird zur Sackgasse, niemand hängt fest. **[Muss]**
- Die Strecke wird nicht gerader und nicht leerer. **[Muss]**
- Die Stelle bleibt einzigartig und passt weiter zur Geschichte. **[Muss]**

### Besonderheiten der Berge

`Place` setzt einen Berg neu zusammen und verwirft dabei sein gebackenes Licht. Auf allen Bergen außer First Thaw darum nur, wenn ein
neues Licht schon erlaubt ist. **[Muss]**

| Berg | Beachten |
| --- | --- |
| Village Run | Maßstab für die Medaillen: Das Schrittmachertempo hängt an ihnen |
| First Thaw | Keine Wege, kein Rennen, keine Tore, keine Trigger, keine Häuser. Hängt mit Hütte und Trickrampe zusammen: nach einer Änderung beide ansehen |
| Whiteout City | Schmaler Schneestreifen bei z 4280 und ein Klotz am Büro: bekannte Schwachstellen, beim nächsten Umbau mitnehmen |
| Runaway Express | Nach `Place` immer `RailsBuild.Finish`. Aufholen ist hier am schwersten: nicht noch enger machen ohne Umweg |
| Frozen Wave | Nach neuem Licht die Sonnenstreifen zwischen den Eissäulen im Schnee wieder glätten, sonst blitzt es beim Fahren. Graue Klippe bei z 2626 bis 2644 ist offen |
| Midnight Fair | Nach `Place` zweimal `FairBuild.Heaps`. Bei z 1845 und z 4420 offene Stellen |
| Dragon's Rest | Vor neuem Licht mit `DRAGON_BAKE=1` bauen. Kantenlauf nicht wiederholen. Der Körper des Drachen hat vereinfachte Kollision |
| Moon Drop | `tuck_under.py` nie noch einmal laufen lassen. Felsdecken bei z 2690 bis 2900 offen. Kein Blitzen im Himmel |
| Black Abyss | Bodenlose Spalten behalten ihre Schneebrücken |
| Ember Bowl | Zwischen z 3139 und 3973 fehlen Kisten |

## 20. Prüfliste

**Form**
- [ ] Idee in einem Satz, Geschichte in drei bis sechs Sätzen
- [ ] Kein Abschnitt gleicht einem anderen, auch nicht auf anderen Bergen
- [ ] Mindestens 30 Änderungen je km, nie mehr als 150 m ohne eine
- [ ] Neigung wechselt mindestens 10-mal je km
- [ ] Mindestens 50° Richtungswechsel auf 100 m, eine Kehre ab 140°
- [ ] Kurvenabstände ungleich, 200 m Abstand der Strecke zu sich selbst
- [ ] Mindestens 35 % Rinne
- [ ] 4 bis 6 Engstellen von 6 bis 12 m, jede anders, mit Trichter davor, Weite dahinter und Umweg

**Steilwandkurven**
- [ ] Mindestens 4, jede anders, eine davon groß
- [ ] Jede Kurve ab 80° hat eine tragende Wand
- [ ] Alles unter 100 m Radius ist Steilwand
- [ ] Boost-Lichter und Kisten im oberen Drittel, schon vor der Kurve zu sehen
- [ ] Die obere Linie ist gemessen 0,5 bis 1,5 s schneller
- [ ] Zu langsam oben heißt abrutschen, nicht stürzen
- [ ] Mit vollem Boost fliegt niemand hinaus
- [ ] Die ganze Wand zählt zur Strecke, die Tore passen zur hohen Linie

**Vorbilder und Fundstellen**
- [ ] Jedes Vorbild steht im Plan, mit mindestens drei Unterschieden
- [ ] Nichts aus fremden Spieldateien im Projekt
- [ ] Drei Fundstellen, in drei Abschnitten, ohne Boost erreichbar
- [ ] Ein besonderes Board mit eigenem Versteck, erst mit allen Funden und zweimal Gold zu sehen (First Thaw: alle Funde und eine saubere Abfahrt)

**Nur bei Änderungen**
- [ ] Bilder und Messwerte vorher und nachher
- [ ] Alles aus „Was zieht was mit?“ erledigt
- [ ] Besonderheiten des Berges gelesen
- [ ] Kein Sprung höher oder weiter, keine neue Abkürzung

**Fahren**
- [ ] Alle Wege, langsam, normal, schnell und mit Boost: jeder kommt an
- [ ] Sechs nebeneinander ohne Rempler gegen Wände
- [ ] Mindestens 7 Sprünge je km, Landungen unter 17 und 28 m/s
- [ ] Jede Schiene ist erreichbar und endet sicher
- [ ] Niemand hängt fest

**Hindernisse und Schummeln**
- [ ] Liste aller Dinge ohne Collider, die ein Board erreichen kann: leer
- [ ] Jede Art einmal angefahren, streifend und frontal: jeder Treffer kostet Tempo und ist zu hören
- [ ] Keine unsichtbare Wand, kein Collider mehr als 0,3 m neben dem Bild
- [ ] An jeder Kurve innen geschnitten, über jeden Rand gesprungen: nie schneller
- [ ] Zurücksetzen bringt weder Zeit noch Tempo noch Boost
- [ ] Jede geplante Abkürzung steht im Plan, mit gemessener Ersparnis

**Aussehen und Technik**
- [ ] Keine doppelten Flächen, Lücken oder schwebenden Teile
- [ ] Kollision passt zum Bild
- [ ] Höchstens 120.000 Dreiecke und 80 Aufrufe an der schwersten Stelle
- [ ] Keine Blitze, keine Hell-dunkel-Streifen, Effekte klein
- [ ] Auf einer Quest 2 gefahren, sonst steht im Bericht: nicht getestet

## 21. Was noch offen ist

Diese Werte sind gerechnet oder geschätzt. Der Umbau von Frozen Wave soll sie klären, danach werden sie hier ersetzt:

- ob 86° und 28 m Radius auch im Headset gut zu fahren sind
- wie eng eine Engstelle mit vollem Boost und mehreren Fahrern sein darf
- wie viel Boost eine Reihe Lichter gibt und wie viel Zeit die obere Linie spart
- ob enge Kehren in VR angenehm sind
- was Steilwände auf der Quest 2 kosten
- wie viel Tempo nachgebende und weiche Dinge kosten sollen
- wie viel eine geplante Abkürzung sparen darf
- ob zwei lange Sprünge je Drittel für drei Über-Tricks reichen
