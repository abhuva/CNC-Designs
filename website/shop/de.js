// German workshop labels. Product IDs, option keys and shared URLs stay language-neutral.
const german={
  'Sketchbook':'Skizzenbuch','Workshop':'Werkstatt','Learn & play':'Spielen & lernen','About':'Über mich','My set':'Mein Set',
  'Collection':'Übersicht','Build guide':'Bauweise','Try a setup':'Aufbau wählen','Choose a board or lane':'Brett oder Bahn wählen',
  'Workshop preview · No orders':'Vorschau · Keine Bestellungen','Drag to rotate':'Zum Drehen ziehen',
  'Start with a game':'Mit einem Spiel anfangen','More games ↗':'Weitere Spiele ↗','Same five pieces':'Dieselben fünf Teile',
  'One row or three tables?':'Eine Reihe oder drei Tische?','One row':'Eine Reihe','Three tables':'Drei Tische',
  'Try these five pieces →':'Diese fünf ausprobieren →','Mix and match the lanes':'Bahnen kombinieren',
  'Compare build options':'Bauweisen vergleichen','Standalone board':'Eigenständiges Brett',
  'Choose a base · From':'Unterbau wählen · ab','Example price for the board alone':'Beispielpreis ohne Bälle',
  'Side by side':'Nebeneinander','What holds them together?':'Was hält sie zusammen?',
  'In my workshop':'In meiner Werkstatt','About me →':'Über mich →','Browse the open designs →':'Zu den offenen Entwürfen →',
  'How I make the boards and price them':'Wie ich die Bretter baue und kalkuliere',
  'Design preview · Example prices in euros · No orders':'Entwurf · Beispielpreise in Euro · Keine Bestellungen',
  '← Board and lanes':'← Brett und Bahnen','Add a board or lane':'Brett oder Bahn hinzufügen','Board and lanes':'Brett und Bahnen',
  'Choose a standalone Juggleboard or put together a row of modular lanes.':'Such dir ein Juggleboard aus oder stell eine Reihe einzelner Bahnen zusammen.',
  'Edit':'Ändern','Duplicate':'Verdoppeln','Move up':'Nach oben','Remove':'Entfernen','Save my set as a text file ↓':'Set als Textdatei speichern ↓',
  'Board base':'Unterbau','Five lanes · 960 × 600 mm':'Fünf Bahnen · 960 × 600 mm',
  'The rails sit 64 mm apart and curve into a pocket at each end.':'Die Schienen liegen 64 mm auseinander und laufen an beiden Enden in eine Mulde aus.',
  'Four screw-on rubber feet lift the board 15 mm above the table so the balls can settle in the pockets.':'Vier angeschraubte Gummifüße heben das Brett 15 mm an. So haben die Bälle Platz in den Mulden.',
  'I glue a third sheet underneath for a stiffer board. All five lanes stay open underneath. The board sits directly on the table.':'Die dritte Lage macht das Brett steifer. Alle fünf Bahnen bleiben unten offen. Das Brett liegt direkt auf dem Tisch.',
  'This board stands on its own, without cords or magnets. Based on Craig Quat’s Juggleboard. The five 80 mm balls are shown for illustration and aren’t included.':'Dieses Brett steht für sich, ohne Schnüre oder Magnete. Es basiert auf Craig Quats Juggleboard. Die fünf abgebildeten 80-mm-Bälle sind nicht enthalten.',
  'Connection':'Verbindung','Wood finish':'Oberfläche','EigenArts mark':'EigenArts-Zeichen','EigenArts signature':'EigenArts-Schriftzug',
  'Rounded edges':'Runde Kanten','6 mm roundover on the top sheet only.':'6 mm Radius, nur auf der oberen Platte.',
  'Round over the exposed rim.':'Die freiliegenden Kanten abrunden.',
  'Two cords join the whole row. Magnets add a pull between neighbouring lanes that both have them.':'Zwei Schnüre verbinden die ganze Reihe. Für eine zusätzliche Magnetverbindung brauchen beide Nachbarn Magnete.',
  'Included':'Inklusive','Cord only':'Nur Schnur','Cord + magnets':'Schnur + Magnete',
  'Two layers + feet':'Zwei Lagen + Füße','Three layers':'Drei Lagen','Sage spray':'Salbeigrün gesprüht',
  'Oil':'Öl','Clear varnish':'Klarlack','Coloured varnish':'Buntlack','None':'Ohne','Paint':'Farbe','Laser':'Laser','Engraved':'Gravur',
  'Sage':'Salbei','Sky':'Himmelblau','Butter':'Buttergelb','Coral':'Koralle','Cream':'Creme',
  'Full board':'Ganzes Brett','Full lane':'Ganze Bahn','Underside':'Unterseite','Logo detail':'Logo','Inside':'Innen','Cord wrap':'Wicklung','Together':'Zusammen',
  'What can I change?':'Was kann ich ändern?','One lane at a time':'Bahn für Bahn','Tracks + pendulum':'Bahnen + Pendel','Domino + curves':'Domino + Kurven',
  'Two cords through the row':'Zwei Schnüre durch die Reihe','Follow the cords':'Schnüre ansehen','See the wrap':'Wicklung ansehen',
  'Magnets under the wood':'Magnete unter dem Holz','Look inside the joint':'In die Verbindung schauen',
  'Feet or a third layer?':'Füße oder eine dritte Lage?','2 layers + feet':'2 Lagen + Füße','3 layers':'3 Lagen',
  'Where your hand rests':'Wo deine Hand aufliegt','Square edge':'Gerade Kante','Rounded edge':'Runde Kante',
  'Wood grain or colour?':'Maserung oder Farbe?',
  'Four straight tracks and a pendulum':'Vier gerade Bahnen und ein Pendel','Three curves between two Domino lanes':'Drei Kurven zwischen zwei Domino-Bahnen',
  'Two cords through three tracks':'Zwei Schnüre durch drei Bahnen','A braided cord round the stick':'Geflochtene Schnur um das Holzstäbchen',
  'Four magnet pairs along the joint':'Vier Magnetpaare pro Längsseite','Two sheets on four rubber feet':'Zwei Platten auf vier Gummifüßen',
  'Three sheets without feet':'Drei Platten ohne Füße','Square upper edge':'Gerade Oberkante','Rounded upper edge':'Runde Oberkante',
  'Oiled plywood':'Geöltes Sperrholz','Sage green varnish':'Salbeigrüner Lack',
  'Adult workshop study. Loose cords can be dangerous for young children.':'Entwurf für Erwachsene. Lose Schnüre können für Kleinkinder gefährlich sein.'
};
const label=text=>de&&Object.hasOwn(german,text)?german[text]:text;
function localise(root){
  if(!de)return;
  const nodes=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{
    acceptNode:n=>n.parentElement.closest('script,style,svg')?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT
  });
  while(nodes.nextNode()){
    const n=nodes.currentNode,key=n.data.trim();
    if(key&&label(key)!==key)n.data=n.data.replace(key,label(key));
  }
}
if(de){
  const copy=(selector,...values)=>{
    const targets=document.querySelectorAll(selector);
    values.forEach((value,i)=>targets[i].textContent=value);
  };
  document.querySelector('.intro h1').innerHTML='Was wollen <br>wir <em>spielen?</em>';
  copy('.makerLine','Ich bin Marc, Zirkusartist und Zirkuspädagoge in Halle. Ich baue meine Requisiten in kleinen Stückzahlen. Hier kannst du Bahnen kombinieren, die Bauweise ändern oder die Zeichnungen mitnehmen.');
  copy('#prompt','Rolle einen Ball über den Tisch. Dein Gegenüber kann mit einer Welle aus Holzkarten antworten. Was passiert, wenn noch ein Pendel dazukommt?');
  copy('#stations p:not(.kicker)','Leg zwei gerade Bahnen, ein Domino, eine Kurve und ein Pendel nebeneinander. Beim nächsten Mal verteilt ihr sie auf drei Tische. Zwei rollen sich Bälle zu, zwei kippen die Karten und jemand probiert Pendel und Kurve aus.');
  copy('.boardCard p:not(.kicker)','Alle fünf Bahnen liegen auf einem Brett. Der Ball läuft am Ende in eine Mulde. Du kannst Unterbau, Oberfläche, Kanten und Schriftzug wählen. Das Brett lässt sich nicht mit den einzelnen Bahnen verbinden.');
  copy('.join p:not(.kicker)','Alle vier Bahnen passen nebeneinander. Vier runde Laschen helfen beim Ausrichten. An beiden Enden läuft eine Schnur durch die Aluminiumröhrchen.',
    'Ich wickle die Enden um Holzstäbchen. Die letzte Windung sitzt zwischen Stäbchen und Bahn. Wie gut das hält, muss ich noch messen.',
    'Zusätzliche Magnete wirken paarweise. Die Schnüre bleiben immer dabei.');
  copy('#workshop div+div p','Ich bin Zirkusartist und Zirkuspädagoge. Zwischen Auftritten und Kursen baue ich in Halle Requisiten. Ich arbeite allein und mache immer nur ein paar Stück auf einmal.',
    'Jede Bahn hat drei Lagen Sperrholz. Ich fräse die Schienen und Umrisse auf der CNC, verleime die Lagen und bearbeite die Oberfläche von Hand. Diesen Aufwand rechne ich in den Preis ein.',
    'Beim Juggleboard fräse ich alle fünf Bahnen in dieselbe Platte. Pro Lage gibt es nur einen Außenumriss. Mit Gummifüßen entfällt die dritte Lage.',
    'Meine Zeichnungen stehen unter CC BY-SA 4.0. Du kannst sie ändern und weitergeben.');
  copy('#features>p:not(.kicker)','Wähle die Bewegungen und dann die Bauweise. Die Beispiele verändern dein gespeichertes Set nicht.');
  copy('#features section p',
    'Zwei gerade Bahnen kannst du einzeln oder nebeneinander nutzen. Jede Grundplatte misst 960 × 120 mm. Später kannst du andere Bewegungen ergänzen.',
    'Stell ein Pendel zwischen vier gerade Bahnen. Beim nächsten Mal setzt du drei Kurven zwischen zwei Domino-Bahnen.',
    'Ich richte die Enden aus, ziehe vorne und hinten eine geflochtene Schnur durch die Röhrchen und wickle sie auf beiden Seiten um ein Holzstäbchen.',
    'Die Schnüre sollen die Bahnen beim Ziehen und Schieben zusammenhalten. Etwas Spiel bleibt. Die Schnüre funktionieren unabhängig von den Magneten und bleiben immer dabei.',
    'Ich mag das leise Klicken beim Zusammenfügen. Vier Magnetpaare pro Längsseite helfen beim Ausrichten. Beide Bahnen brauchen dafür Magnete. Runde Laschen helfen gegen Verrutschen.',
    'Bei 2 mm Holz vor jedem Magneten schätze ich die Zugkraft aller vier Paare beim geraden Auseinanderziehen auf etwa 15 kg Kraft (147 N). Von einem Ende her geht es leichter.',
    'Beim Juggleboard sinken die Bälle in den Mulden bis unter die zweite Platte. Vier Gummifüße schaffen den nötigen Platz.',
    'Im Kindergarten liefen die Kinder ständig über meine Bretter. Deshalb habe ich eine dritte Lage daruntergeleimt. Das Brett wird steifer und liegt ohne Füße auf dem Tisch. Die Mulden bleiben unten offen.',
    'Die einzelnen Bahnen haben immer drei Lagen. So ist Platz für Magnete in der Mitte. Das Juggleboard bleibt bei beiden Unterbauten eigenständig.',
    'Ich glätte die Schnittkanten von Hand. Für eine weichere Kante kann ich die obere Platte abrunden. Die beiden darunter bleiben gerade.',
    'Für die Arbeit mit kleinen Kindern mochte ich Buntlack. Bei Erwachsenen sehe ich oft lieber die Maserung. Probier Öl und Klarlack aus.',
    'Du kannst mein Zeichen weglassen, malen, lasern oder gravieren lassen.');
  copy('#features section small','Lose Schnüre und Schlaufen können für kleine Kinder gefährlich sein. Den Halt muss ich noch testen. Dieser Entwurf ist für Erwachsene.',
    'Das ist eine Schätzung für die geplanten dünneren Wände. Modell und Zeichnungen zeigen noch 3 mm. Einen Messwert am gebauten Paar habe ich noch nicht.');
  for(const [kind,verb,desc] of [
    ['track','Rollen','Rolle einen Ball über den Tisch. Die Mulde am anderen Ende hält ihn, bis jemand ihn zurückrollt.'],
    ['domino','Kippen','Kippe die erste Karte. Am anderen Ende kann dein Gegenüber die Welle zurückschicken.'],
    ['curve','Zurückrollen','Löse den Ball aus der Mulde. Fang ihn auf der anderen Seite ab oder warte auf den Rückweg.'],
    ['pendulum','Schwingen','Öffne die Hand und lass den Ball durch den Rahmen schwingen. Fang ihn auf, wenn er langsamer wird.'],
    ['board','','Rolle abwechselnd mit beiden Händen einen Ball weg. Du kannst allein spielen oder mit jemandem gegenüber.']
  ])Object.assign(products[kind],{desc,verb});
  localise(document.body);
}
