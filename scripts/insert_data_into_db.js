db = db.getSiblingDB('mydb');



//Insert a few URLs to blacklist
db.BlacklistDBModel.insertMany([
  { url: "https://www.amazon.de"},
  { url: "https://x.com"},
  { url: "https://www.facebook.com"},
  { url: "https://de-de.facebook.com"},
  { url: "https://www.federalreserve.gov"}
]);

//Kupper IT GmbH example
//Insert into ExtractorDBResult – valid (Kupper IT GmbH example)
db.ExtractorDBResult.insertOne({
  _id: "bc9e9a42-1a9e-45ff-8978-d50e64ed6693",
  tax_no: "DE813788050",
  pages: [
    {
      url: "https://www.kupper-it.com/impressum",
      date: new Date("2025-06-05T20:55:22"),
      content: `Impressum - KUPPER IT GmbHKontaktSupportNewsletterNewsIT. innovativ. effizient. sicher.HomePortfolioCloud & RechenzentrumCloud ServicesRechenzentrumsbetriebvBox CloudspeicherVeeam Cloud ConnectInfrastrukturen & ProdukteIT-Infrastrukturl\u00f6sungenHard- und SoftwareDigitalisierungDigitalisierungsl\u00f6sungenDataMotive f\u00fcr Autoh\u00e4userDataMotive f\u00fcr AufbereiterHinweisgebersystemFastGate TestcenterFastGate EinlassmanagementIT-SicherheitIT Sicherheitsl\u00f6sungenIT-Security CheckNIS2-Gap-AnalyseNetzwerksicherheitMulti-Faktor-AuthentifizierungDatensicherheitSafer SecSoftware & L\u00f6sungenSoftwarel\u00f6sungenSoftwareentwicklungWebsolutionsDienstleistungen & SupportManaged ServicesDienstleistungenReferenzenUnternehmen\u00dcber KUPPERStandorteZertifizierungenPartnerEngagementKarriereHomeImpressumImpressumAnschriftKUPPER IT GmbHPrager Stra\u00dfe 1504103 LeipzigGesch\u00e4ftsf\u00fchrerDipl. - Ing. Andreas KupperKontaktTelefon:+49 341 305 36 0Telefax: +49 341 305 36 63E-Mail:info(at)kupper-it.comWeb:www.kupper-it.comHandelsregisterAmtsgericht LeipzigHRB 19970Umsatzsteuer-Ident.-Nr.DE 813 788 050Konzept, Design, UmsetzungKUPPER IT GmbHWebsolutionsHaftungshinweisTrotz sorgf\u00e4ltiger inhaltlicher Kontrolle \u00fcbernehmen wir keine Haftung f\u00fcr die Inhalte externer Links. F\u00fcr den Inhalt der verlinkten Seiten sind ausschlie\u00dflich deren Betreiber verantwortlich.BildnachweisDesigned by fullvector / FreepikDesigned by vectorpouch / FreepikDesigned by vvstudio / FreepikDesigned by rawpixel.com / FreepikDas Unternehmen KUPPER IT GmbH ist nicht bereit, an Streitbeilegungsverfahren bei der Schlichtungsstelle teilzunehmen.Zust\u00e4ndige Verbraucherschlichtungsstelle:Allgemeine Verbraucherschlichtungsstelle des Zentrums f\u00fcr Schlichtung e. V.Stra\u00dfburger Str. 877694 KehlTelefon: +49 7851 79579 40Telefax: +49 7851 79579 41Internet:www.verbraucher-schlichter.deE-Mail:mail(at)verbraucher-schlichter.de\u200b\u200b\u200b\u200b\u200b\u200b\u200bDiese Schlichtungsstelle ist eine \u201eAllgemeine Verbraucherschlichtungsstelle\u201c nach \u00a7 4 Absatz 2 Satz 2 VSBG.KontaktStandorteSupportPortfolioCloud & RechenzentrenIT-InfrastrukturenAnwendersoftwareService & Support\u00dcber KUPPER ITKarriereUnternehmenEngagementZertifizierungenNews & EventsNachrichtenVeranstaltungenNewsletter\u00a92025KUPPER IT GmbHWir sind zertifiziert nach:ISO 9001 | ISO 14001 | ISO 27001 | ISO 27018Folgen Sie uns:ImpressumDatenschutzCookie-Einstellungen anpassenRufen sie uns an:+49 341 305360Schreiben Sie uns:info@kupper-it.comSupport-Hotline (0,12 \u20ac/min):+49 180 577 5501`
    },
    {
      url: "https://jobs.kupper-it.com/",
      date: new Date("2025-06-05T20:55:22"),
      content: `IT-Talente gesucht @ KUPPER ITJobsWir sind KupperWir als Arbeitgeber. Hier erfahrt ihr, was uns ausmachtund was wir f\u00fcr eine Arbeitskultur leben.VisionUnser BestrebenKulturKUPPER IT im KernBenefitsDavon profitieren alleEngagementWir \u00fcbernehmen gesellschaftliche VerantwortungDein EinstiegDu m\u00f6chtest gern zum#TeamKupperdazu geh\u00f6ren?Dann informiere dich hier, wie du Teil unseres Teams werden kannst.Dein EinstiegVon Sch\u00fcler*innen bis zu BerufserfahrenenEinstiegsbereicheTechnik, Vertrieb oder VerwaltungOnboardingSo startest du bei unsStandorteHier sind wir t\u00e4tigBlogIT-Talente aufgepasst!Wir suchen engagierte und kluge K\u00f6pfe, die gemeinsam mit unsdie digitale Welt voranbringenwollen. Wir von derKUPPER ITstreben eine Arbeitswelt ohne digitale Barrieren an, in der jeder Mensch zuverl\u00e4ssig, sicher und effizient seiner T\u00e4tigkeit nachgehen kann. F\u00fcr dieses Ziel geben wir t\u00e4glich alles und suchen daher aufgeschlossene Kollegen, die die gleiche Vision haben wie wir: eine IT, die verbindet und der Zukunft zugewandt ist.Unterst\u00fctze uns jetztin diesem Vorhaben undbewirb dichals IT-Systemingenieur, IT-Administrator oder Web-Entwickler im Team KUPPER.Wir freuen uns auf deine Bewerbung.Hier geht's zu den IT-JobsSchau direkt mal rein - virtueller B\u00fcrorundgangNeue Stellen bei Kupper ITOffene StellenBereichStandortPresales Engineer (w/m/d)Consulting / PreSalesLeipzigDetailsSolution Engineer (m/w/d) VMware by BroadcomSystems EngineeringLeipzig,DresdenDetailsIT-Vertrieb Au\u00dfendienst /Accountmanager (m/w/d)SalesG\u00f6rlitz,Chemnitz,Dresden,BerlinDetailsAlle StellenangeboteHands-on statt hands-offWir suchen IT-Talente, die ...... die \u00c4rmel hochkrempeln, Aufgaben angehen und dabei neue Wege beschreiten. Wir suchen nach IT-Frachkr\u00e4ften, die mit anpacken, gestalten, stets neugierig sind und nicht aufh\u00f6ren, Fragen zu stellen. Wir stehen f\u00fcr Hands-on- anstatt f\u00fcr Hands-off-Mentalit\u00e4t und \u00fcberzeugen durch Handlungen und nicht mit leerem Gerede. Du auch? Dannbewirb dich jetztund baue gemeinsam mit uns als Team etwasNeues und Innovativesauf.Unsere BenefitsAls angehendes beziehungsweise ausgebildetes IT-Talent hast du nur das Beste verdient, weshalb wir f\u00fcr dich an dieser Stelle die wichtigstenVorteile unserer IT-Jobszusammengetragen haben. Nat\u00fcrlich kommen noch ein einmaliger Teamspirit, interessante Aufgabenstellungen, eine Menge Gestaltungsspielr\u00e4umeund einePrise Humorhinzu. Der Job soll schlie\u00dflich auch Spa\u00df machen. Klicke dich jetzt durch unsere Benefits und \u00fcberzeuge dich selbst davon, dass es sich lohnt, ins Team KUPPER zu wechseln.JobticketWir unterst\u00fctzen dich bei deinem Arbeitsweg mit einem Jobticket. Je nach Standort und \u00d6PNV-Anbieter mit einem vollen Ticket oder einem Zuschuss.PersonalrabattDu brauchst ein neues Notebook oder\u00a0einen Drucker? Als Mitarbeiter*in kannst du\u00a0neue IT-Hardware aus unserem Sortiment zu verg\u00fcnstigten Konditionen einkaufen.Gute LageUnsere B\u00fcros liegen zentral und sind\u00a0sehr gut mit dem \u00f6ffentlichen\u00a0Personennahverkehr zu erreichen.29 Tage UrlaubUnser Anliegen ist es, dass unsere\u00a0Mitarbeiter*innen den Urlaub voll und ganz genie\u00dfen k\u00f6nnen.\u00a0Daher kommen auf die gesetzlichen 20 Tagen, neun weitere Tage hinzu!Free WiFiIn all unseren Niederlassungen k\u00f6nnen\u00a0unsere Kolleg*innen das WiFi f\u00fcr ihr privates Smartphone nutzen.VertrauensarbeitszeitKontrolle ist gut, Vertrauen ist besser!\u00a0Flexible Arbeitszeiten auf Vertrauensbasis, die zu deinen aktuellen Lebensumst\u00e4nden\u00a0passen.ImpressumDatenschutzCookie-Einstellungen anpassen\u00a92025KUPPER IT GmbH`
    },
    {
      url: "https://www.kupper-it.com/news",
      date: new Date("2025-06-05T20:55:22"),
      content: `News - KUPPER IT GmbHKontaktSupportNewsletterNewsIT. innovativ. effizient. sicher.HomePortfolioCloud & RechenzentrumCloud ServicesRechenzentrumsbetriebvBox CloudspeicherVeeam Cloud ConnectInfrastrukturen & ProdukteIT-Infrastrukturl\u00f6sungenHard- und SoftwareDigitalisierungDigitalisierungsl\u00f6sungenDataMotive f\u00fcr Autoh\u00e4userDataMotive f\u00fcr AufbereiterHinweisgebersystemFastGate TestcenterFastGate EinlassmanagementIT-SicherheitIT Sicherheitsl\u00f6sungenIT-Security CheckNIS2-Gap-AnalyseNetzwerksicherheitMulti-Faktor-AuthentifizierungDatensicherheitSafer SecSoftware & L\u00f6sungenSoftwarel\u00f6sungenSoftwareentwicklungWebsolutionsDienstleistungen & SupportManaged ServicesDienstleistungenReferenzenUnternehmen\u00dcber KUPPERStandorteZertifizierungenPartnerEngagementKarriereHomeNewsKupper IT Champions-Talk: IT-Strategie & Spitzensport hautnah!IT-Wissen, starke Partner und ein spannendes Handballspiel - Ein Event, das begeistert und in Erinnerung bleibt!Mehr lesen19.05.2025VeranstaltungPowerfrauen in der IT: Ein Blick hinter die KulissenWir sind stolz darauf, so viele talentierte Frauen bei Kupper zu haben! In den kommenden Wochen werden wir einige Powerfrauen aus unserem Unternehmen\u2026Mehr lesen14.03.2025Der\u00a0IT-Express: Wissen auf SchienenAm 13. M\u00e4rz fand unser einzigartiges Event, der IT-Express, in Dresden statt und es war eine spannende Mischung aus Fachwissen, Networking und\u2026Mehr lesen13.03.2025VeranstaltungWatchGuard Apogee 2024 - Wir sind Partner of the YearWir waren vom 21. bis 23. Mai auf der WatchGuard Apogee in Amsterdam und wurden vor Ort mit dem \"Partner-of-the-Year-Award\" ausgezeichnet. Wir freuen\u2026Mehr lesen30.05.2024Webinar \"Voller Posteingang ad\u00e9\" zum Digitaltag 2024Kennen Sie das auch: Obwohl Sie Ihre E-Mails m\u00f6glichst gleich beantworten, weiterleiten oder l\u00f6schen und sich eine passende Ordnerstruktur angelegt\u2026Mehr lesen06.05.2024VeranstaltungDurchblick im Daten-Dschungel - NetApp Data Sense WebinarIn einer Zeit, in der Daten das neue Gold sind, wird deren Sicherheit und Verwaltung zum kritischen Erfolgsfaktor f\u00fcr Unternehmen aller Gr\u00f6\u00dfen. Unser\u2026Mehr lesen06.05.2024VeranstaltungRooftop Talk mit WatchGuard zum Thema SOCExperten teilen ihr Wissen, und zwar beim KUPPER IT Rooftop Talk. Gestern haben wir \u00fcber das Thema SOC gesprochen und zusammen mit unserem Partner\u2026Mehr lesen26.04.2024NeuigkeitenErster KUPPER IT Rooftop Talk zum Thema NIS-2Experten teilen ihr Wissen bei unserem neuen Netzwerk-Format, dem KUPPER IT Rooftop Talk. Heute ging es um das Thema NIS-2 und was Unternehmen beim\u2026Mehr lesen29.02.2024NeuigkeitenNetApp-Brunch am Flughafen Leipzig/ HalleZusammen mit unserem Kunden der Mitteldeutschen Flughafen AG sowie unserem Fokuspartner NetApp haben wir am Flughafen Leipzig/ Halle zum ersten Mal\u2026Mehr lesen28.11.2023Neuigkeiten123456KontaktStandorteSupportPortfolioCloud & RechenzentrenIT-InfrastrukturenAnwendersoftwareService & Support\u00dcber KUPPER ITKarriereUnternehmenEngagementZertifizierungenNews & EventsNachrichtenVeranstaltungenNewsletter\u00a92025KUPPER IT GmbHWir sind zertifiziert nach:ISO 9001 | ISO 14001 | ISO 27001 | ISO 27018Folgen Sie uns:ImpressumDatenschutzCookie-Einstellungen anpassenRufen sie uns an:+49 341 305360Schreiben Sie uns:info@kupper-it.comSupport-Hotline (0,12 \u20ac/min):+49 180 577 5501`
    }
  ]
});


//Insert into CompanyDBModel – valid (Kupper IT GmbH example)
db.CompanyDBModel.insertOne({
  _id: "bc9e9a42-1a9e-45ff-8978-d50e64ed6693",
  tax_no: "DE813788050",
  urls: {
    main: "https://www.kupper-it.com/",
    career: "https://jobs.kupper-it.com/",
    news: "https://www.kupper-it.com/news"
  },
  logo: "https://www.kupper-it.com/typo3conf/ext/kp_website_kp/Resources/Public/img/logoKPinvert.svg",
  name: "KUPPER IT GmbH",
  tags: [
    "IT-Infrastrukturlösungen",
    "Cloud Services",
    "Rechenzentrumsbetrieb",
    "IT-Sicherheit",
    "Softwarelösungen"
  ],
  description_long: "Als mitteldeutsches IT-Versorgungsunternehmen mit Hauptsitz in Leipzig sowie Standorten in Berlin und Chemnitz unterstützt die KUPPER IT seine Kunden mit einem breiten Produkt- und Dienstleistungsportfolio, welches durch tief greifende Kenntnisse sowie über 25 Jahre Markterfahrung gestützt wird. Auf diesem Know-how aufbauend besitzen Kupper IT-Kompetenzen und -Fähigkeiten, die nahezu jedes Szenario lösen lassen. Kluge Köpfe und innovative Denker sind dafür unser wichtigstes Kapital, um individuelle zugeschnittene Lösungen zu schaffen. KUPPER IT gestaltet gemeinsam mit seinen Kunden und Partnern IT-Lösungen, die individuell nicht nur Geschäftsprozesse, Aufgaben und Informationsflüsse digitalisieren, sondern die in eben dieser ganzheitlichen Betrachtung auch Raum dafür geben, die sich drastisch verändernde Welt des Arbeitsplatzes in Einklang zur persönlichen Entwicklung der Menschen zu stellen. Die Verfügbarkeit und Sicherheit ihrer Daten liegt in KUPPER ITs Verantwortung. Für die optimale IT-Sicherheit sind bei KUPPER IT leistungsstarke Technologien und ein Team von erfahrenen und zertifizierten Ingenieuren rund um die Uhr aktiv. KUPPER IT lässt dabei hinsichtlich ihrer Prozesse auch mal in die Karten blicken und sind stolz, dass ihre Arbeit im Unternehmen und im Rechenzentrum den ISO Standards 27001 und 27018 für Cloud Service Provider sowie der Qualitätssicherung nach ISO 9001 genügt.",
  description_short: "KUPPER IT GmbH bietet innovative, effiziente und sichere IT-Lösungen an. Das Unternehmen ist spezialisiert auf Cloud & Rechenzentrum Services, IT-Infrastrukturlösungen, Digitalisierung, IT-Sicherheit und Softwareentwicklung.",
  use_cases: [
    {
      title: "Cloud Services",
      description: "Innovative Cloud Services auf höchstem technologischem Niveau. Als Cloud Services oder auch Cloud Computing Anbieter stellet KUPPER IT ihnen Ressourcen wie etwa Server, Speicher, Datenbanken und Software über das Internet, so zu sagen aus der Cloud zur Verfügung. Das ermöglicht ihnen eine bedarfsorientiert Skalierungen sowie die Erreichung einer hohen Innovationsfähigkeit und Flexibilität bei gleichzeitig hochverfügbaren und sicheren Datenverarbeitungsprozessen. So können sie ihre IT an die jeweils aktuelle Geschäftssituation anpassen. Die Bereitstellung von KUPPER ITs Cloud Services erfolgt stets nach dem pay-as-you-use Modell, bei dem ausschließlich nach tatsächlicher Nutzung abgerechnet wird. Somit können sie ihre Betriebskosten senken und langfristige Investitionen in IT-Infrastruktur gehören der Vergangenheit an.",
      references: []
    },
    {
      title: "IT-Infrastrukturlösungen",
      description: "Planung, Implementierung und Betrieb von IT-Infrastrukturen. KUPPER IT ist ihr Partner für hochverfügbare und individuell entwickelte IT-Infrastrukturen. KUPPER IT setzt für sie bedarfsgerechte, kostenorientierte und stets erweiterbare IT-Lösungen um. Die Individualität der Anforderungen an IT-Infrastrukturen und die unterschiedlichen Einsatzgebiete erfordern eine hohe themenübergreifende Lösungskompetenz. Verbunden mit bedarfsgerechter und kostenorientierter Betrachtung gibt KUPPER IT ihnen Infrastrukturlösungen an die Hand, die jeden Bereich ihres Unternehmens erreichen und verbinden.",
      references: []
    }
  ],
  references: [],
  contact: {
    contact_partner: "Dipl. - Ing. Andreas Kupper",
    street: "Prager Straße",
    no: "15", 
    zip: "04103",
    city: "Leipzig",
    phone: "+49341305360",
    email: "info@kupper-it.com",
    coordinates: {
                "lat": 51.3341,
                "lon": 12.3937
    }
  },
  last_update: new Date("2025-07-17T13:03:32"),
  key_facts: [
    "Cloud Computing Rechenzentren",
    "Infrastrukturen & Produkte",
    "Anwendersoftware Lösungen",
    "Dienstleistungen Support",
    "ISO 9001 zertifiziert",
    "ISO 14001 zertifiziert",
    "ISO 27001 zertifiziert",
    "ISO 27018 zertifiziert",
    "Hauptsitz in Leipzig"
  ]
});

//Insert into CompanyOverviewDBModel – valid (Kupper IT GmbH example)
db.CompanyOverviewDBModel.insertOne({
  _id: "bc9e9a42-1a9e-45ff-8978-d50e64ed6693",
  logo: "https://www.kupper-it.com/typo3conf/ext/kp_website_kp/Resources/Public/img/logoKPinvert.svg",
  name: "KUPPER IT GmbH",
  description: "KUPPER IT GmbH bietet innovative, effiziente und sichere IT-Lösungen an. Das Unternehmen ist spezialisiert auf Cloud & Rechenzentrum Services, IT-Infrastrukturlösungen, Digitalisierung, IT-Sicherheit und Softwareentwicklung.",
  location: {
    street: "Prager Straße",
    no: "15",
    zip: "04103",
    city: "Leipzig",
    coordinates: {
                "lat": 51.3341,
                "lon": 12.3937
    }
  },
  tags: [
    "IT-Infrastrukturlösungen",
    "Cloud Services",
    "Rechenzentrumsbetrieb",
    "IT-Sicherheit",
    "Softwarelösungen"
  ]
});

//E-dox example
//Insert into ExtractorDBResult – valid (E-dox example)
db.ExtractorDBResult.insertOne({
  _id: "96ee7900-c1a0-48d0-a2aa-301c50ce0aff",
  tax_no: "DE223921079",
  pages: [
    {
      url: "https://www.e-dox.ag/",
      date: new Date("2025-06-05T20:18:49"),
      content: `WIR LÖSEN DEN KNOTEN IN DEINEN BETRIEBLICHEN ABLÄUFEN IN 3 MONATEN

KI & DIGITALISIERUNG VERSPRECHEN, BETRIEBLICHE ABLÄUFE ZU VEREINFACHEN. VIELE UNTERNEHMEN SCHEITERN JEDOCH AN DER KOMPLEXITÄT DIESER AUFGABE.

WIR FÜHREN UNTERNEHMEN DURCH DEN WANDEL – INKLUSIVE DER UMSETZUNG.
Kontaktiert uns!
Chat mit KI-Beraterin
Digitalisierung auf Augenhöhe, hier die Stimme unserer Kunden:

    „Durch die Lösung der e-dox AG konnten wir unser papiergebundenes Archiv unkompliziert in eine digitale Struktur überführen und profitieren jetzt von einer verbesserten Verfügbarkeit und Bereitstellung von Informationen.“

René Schubert, Geschäftsführer, Deutsche Krankenhaus TrustCenter und Informationsverarbeitung GmbH

    „Es hat uns arbeitsorganisatorisch und auch als „Mannschaft“ einen großen Schritt vorangebracht, gemeinsam mit der e-dox AG agile Methoden in unserem dynamischen Team anzuwenden. Besonders die Daily Scrums werden wir auf alle Fälle weiter führen und fest in unsere Teamorganisation integrieren. Es ist für alle Mitarbeiter im Team ein tolle neue Erfahrung und hat uns definitiv weitergebracht! “

Steffen Landschreiber, Leiter Geschäftsstelle SC DHfK Handball, www.scdhfk-handball.de

    „Seit über 10 Jahren sind wir Kunde der e-dox AG und sehr zufrieden.
    Unsere Xerox-Multifunktionsgeräte sind äußerst zuverlässig und nehmen
    uns in Zeiten der Digitalisierung sehr viel Arbeit ab. Mit dem Managed
    Print Service haben wir zudem ein (Rundum-)Sorglos-Paket gebucht,
    damit sich daran auch nichts ändert.“

Lutz Lange, Geschäftsführer Teamwerk, www.teamwerk.com

    „Durch die Nutzung des Dokumentenmanagementsystems der e-dox AG können wir unsere Daten DSGVO-konform verwalten. Mit Hilfe von Workflows optimieren wir zudem unsere Prozesse.“

Jan Hartlieb, Geschäftsführer, Sachsen Asset Management GmbH

    „Mit der Einführung des Dokumentenmanagementsystems durch die e-dox AG haben wir die Digitalisierung unserer Dokumente und Geschäftsprozesse realisiert. Die Effekte spüren wir in unserer täglichen Arbeit, z.B. durch die erhebliche Reduzierung der Suchzeiten nach Informationen. “

Tom Schilling, Geschäftsführer, Ingenieurbüro Schilling
New Work, Digitalisierung, Technik & Methoden:

Agil im Team digitalisieren: Prozesse effektiver gestalten

Immer mit Menschen, immer individuell: Mehrwert

Meine digitale Arbeitswelt: die Menschen stärkt
New Work, Digitalisierung, Technik und Methoden

Wir sind die e-dox AG und unterstützen in und um Leipzig und Magdeburg Unternehmen dabei Arbeitswelten zu gestalten die Menschen stärken. Wir arbeiten nach New Work Prinzipien. Wir möchten das Arbeit nicht schwächt sondern stärkt. Der Digitalisierung haben wir uns verschrieben. Wir digitalisieren, automatisieren und gestalten. Für mehr Zeit für wertschöpfende Aufgaben. Technik und Methoden bringen wir mit und geben die Erfahrung weiter.

Hin zu einer Arbeitswelt, die Menschen zufriedener, wirksamer und gestärkter ihre Arbeit erledigen lässt.
Mehr Informationen zu epido

BAUE DIE DIGITALE ARBEITSWELT, DIE DICH UND DEIN UNTERNEHMEN STÄRKT!

Egal ob schon ein Plan vorliegt oder ihr noch unschlüssig seit, wo man anfängt.
Mehr Informationen direkt oder allgemein zu uns. Auf deine Art!
Leistungen
Wer wir sind
Blog
Geschäftsprozesse digitalisieren. Gestärkt und effektiv arbeiten!

Mit Geräten erweitert man die digitale Arbeitswelt recht schnell um einen neuen Assistenten. Medientechnik erleichtert Geschäftsprozesse. Hier arbeiten wir seit 1999 mit Multifunktionsgeräten von Xerox®.


Wie können wir effektiv auch mit Geräten vor Ort oder hybrid zusammen arbeiten? Wie verknüpfen wir Geräte, Dienste und befähigen Menschen diese zu nutzen?

Mit Software verbessert man Geschäftsprozesse für die digitale Arbeitswelt – egal ob man speichert, archiviert, teilt oder kommuniziert. Hier bieten wir 360° Lösungen und Eigenentwicklungen für das Informationsmanagement.

Wie können wir Geschäftsprozesse über Software und Dienste so abbilden, das man mehr schafft? Wie können wir Informationen bereitstellen, dass diese unabhängig von Ort und Umgebung verfügbar sind?

Auch in der digitalen Arbeitswelt arbeitet man immer mit Menschen. Wir sind der Meinung das Arbeit stärken kann und bedienen uns Methoden der Softwareentwicklung agil und digital die Arbeitswelt zu verbessern.

Wie können wir das Thema Veränderung unterstützend begleiten? Wie stellen wir die beste Arbeitsumgebung für unser Team bereit?

Mensch + Software + Geräte = digitale Arbeitswelt
Mehr Informationen zum Team
Sprechen wir miteinander!
Mehr Informationen zu Lösungen

Mit mehr Zeit in meiner Arbeitswelt würde ich
mehr Aufträge abarbeiten
Mehr Zeit für das Wesentliche direkt auf unserer Kontaktseite!
Hier die neuesten Artikel von der e-dox AG:

Die versteckte Zeitfalle in deinem Unternehmen

Wir verschwenden wenig Zeit mit der Suche nach Dokumenten. Wirklich. Können wir uns nicht leisten. Im Moment ist unser Marcus in Griechenland, um bei der M-Files-Konferenz noch weiter in das Thema vorzudringen, aber auch um [...]

Cloud, On Premise und Hybrid Cloud

Cloud, On-Premise und Hybrid Cloud: Was sich geändert hat und warum du heute gut beraten bist, in die Cloud zu gehen In den letzten Jahren hat sich in der Welt der IT-Modelle einiges verändert. Besonders [...]

5 Gründe für’s Bloggen aktualisiert

Leipzig, 2025 – Ja, du liest richtig: Dieser Artikel basiert auf einem unserer frühesten Blogbeiträge aus dem Jahr 2017. Warum wir ihn wieder hervorholen? Weil er nach wie vor aktuell ist – und gleichzeitig [...]

Mitgestalten statt konsumieren

Mitgestalten statt konsumieren: Welches Thema soll unser nächstes Webinar haben? Wir bei der e-dox AG sind davon überzeugt: Digitale Inhalte machen dann wirklich Sinn, wenn sie konkret helfen. Genau deshalb wollen wir unser nächstes [...]

M-Files mit neuen Funktionen

Neue Funktionen bei M-Files: Desktop-Kollaboration für eine bessere Zusammenarbeit An dieser Stelle eine Nachricht vor allem an Kunden und M-Files-Nutzer, aber auch Interessenten. Es gibt Neuigkeiten bei M-Files, die das Arbeiten mit Dokumenten noch [...]

Aktuelle digitale Trends und die Rolle der KI

Im Jahr 2017 haben wir einen Blick auf die kommenden fünf Jahre der digitalen Technologie-Trends geworfen. Heute, im Jahr 2025, ist es an der Zeit, erneut in die Zukunft zu schauen und die aktuellen Entwicklungen [...]`
    },
    {
      url: "https://www.e-dox.ag/blog/",
      date: new Date("2025-06-05T20:18:49"),
      content: `
Blog
Neuigkeiten, Tipps, Tricks, Drucken, Optimieren, hybrides Arbeiten, IT-Sicherheit und Xerox auf dem Blog der e-dox AG

    Startseite
    Blog

    Kostenfreie Neuigkeiten von den Architekten digitaler Arbeitswelten
    Tipps und Tricks zum Drucken, Optimieren und hybriden Arbeiten

    IT-Sicherheit, Green-IT und Xerox®

Die versteckte Zeitfalle in deinem Unternehmen

Mai 7, 2025|Tipps

Wir verschwenden wenig Zeit mit der Suche nach Dokumenten. Wirklich. Können wir uns nicht leisten. Im Moment ist unser Marcus in Griechenland, um bei der M-Files-Konferenz noch weiter in das Thema vorzudringen, aber auch um zu präsentieren, dass ein kleines [...]
Read More

Cloud, On Premise und Hybrid Cloud

April 29, 2025|Tipps

Cloud, On-Premise und Hybrid Cloud: Was sich geändert hat und warum du heute gut beraten bist, in die Cloud zu gehen In den letzten Jahren hat sich in der Welt der IT-Modelle einiges verändert. Besonders die Entscheidung, ob man auf [...]
Read More

5 Gründe für’s Bloggen aktualisiert

April 15, 2025|Tipps

Leipzig, 2025 – Ja, du liest richtig: Dieser Artikel basiert auf einem unserer frühesten Blogbeiträge aus dem Jahr 2017. Warum wir ihn wieder hervorholen? Weil er nach wie vor aktuell ist – und gleichzeitig zeigt, wie sehr sich Kommunikation, [...]
Read More

Mitgestalten statt konsumieren

April 9, 2025|News

Mitgestalten statt konsumieren: Welches Thema soll unser nächstes Webinar haben? Wir bei der e-dox AG sind davon überzeugt: Digitale Inhalte machen dann wirklich Sinn, wenn sie konkret helfen. Genau deshalb wollen wir unser nächstes Webinar gemeinsam mit euch gestalten! [...]
Read More

M-Files mit neuen Funktionen

April 1, 2025|News

Neue Funktionen bei M-Files: Desktop-Kollaboration für eine bessere Zusammenarbeit An dieser Stelle eine Nachricht vor allem an Kunden und M-Files-Nutzer, aber auch Interessenten. Es gibt Neuigkeiten bei M-Files, die das Arbeiten mit Dokumenten noch effizienter und flexibler machen: Die [...]
Read More

Aktuelle digitale Trends und die Rolle der KI

März 20, 2025|News

Im Jahr 2017 haben wir einen Blick auf die kommenden fünf Jahre der digitalen Technologie-Trends geworfen. Heute, im Jahr 2025, ist es an der Zeit, erneut in die Zukunft zu schauen und die aktuellen Entwicklungen zu beleuchten. Ein zentraler Aspekt [...]
Read More

KI ist überall – auch bei der e-dox AG

März 11, 2025|Tipps

Künstliche Intelligenz (KI) bei e-dox AG: Mehr als nur ein Buzzword Wenn du an e-dox AG denkst, kommt dir wahrscheinlich zuerst Digitalisierung, Dokumentenmanagement oder Drucker in den Sinn. Doch Künstliche Intelligenz (KI)? Das verorten die wenigsten bei uns – und [...]
Read More

Warum Bewertungen für uns alle wichtig sind

März 3, 2025|Tipps

Kundenstimmen, Vertrauen & Empfehlungen – Warum Bewertungen so wertvoll sind! Es gibt viele Wege, wie Unternehmen wachsen. Durch innovative Produkte, einen exzellenten Service oder smarte Marketingstrategien. Doch wenn wir ganz ehrlich sind, gibt es eine Sache, die alle anderen Maßnahmen [...]
Read More

Erfolgsstory malerwerkstätten.com kommt

Februar 17, 2025|News, Produkte

Manchmal dauert die Entstehung etwas Besonderen ein wenig. Die Erfolgsstory mit den malerwerkstätten.com ist bereits geschrieben, aber noch nicht (genug) nach außen getragen. Gesellschaftlich passiert gerade viel, wir stehen vor den Bundestagswahlen. Krankheitswelle nach Krankheitswelle macht die Runde und auch [...]
Read More

Aktuelle Trends in der Arbeitswelt 2025

Februar 10, 2025|News

Die digitale Arbeitswelt entwickelt sich rasant weiter und prägt maßgeblich die Art und Weise, wie wir arbeiten. Im Arbeitsweltalltag gestalten wir unsere Arbeitswelt und die unserer Kunden. Mit Neugier und Interesse haben wir unseren Finger auf dem Puls. Im Jahr [...]
Read More`
    },
    {
      url: "https://www.e-dox.ag/impressum/",
      date: new Date("2025-06-05T20:18:49"),
      content: `e-dox AG
 Maximilianallee 2
 04129 Leipzig
Telefon: 0341 – 3034 59 0
 Telefax: 0341 – 3034 59 99
 E-Mail: leipzig(at)e-dox.ag
Vorstand: Marcus Putschli
 Aufsichtsratsvorsitzender: Josef Putschli
Amtsgericht Leipzig, HRB 19294
 Umsatzsteuer-ID: DE 223921079
Haftung für Inhalte
Als Diensteanbieter sind wir gemäß § 7 Abs.1 TMG für eigene Inhalte auf diesen Seiten nach den allgemeinen Gesetzen verantwortlich. Nach §§ 8 bis 10 TMG sind wir als Diensteanbieter jedoch nicht verpflichtet, übermittelte oder gespeicherte fremde Informationen zu überwachen oder nach Umständen zu forschen, die auf eine rechtswidrige Tätigkeit hinweisen.
Verpflichtungen zur Entfernung oder Sperrung der Nutzung von Informationen nach den allgemeinen Gesetzen bleiben hiervon unberührt. Eine diesbezügliche Haftung ist jedoch erst ab dem Zeitpunkt der Kenntnis einer konkreten Rechtsverletzung möglich. Bei Bekanntwerden von entsprechenden Rechtsverletzungen werden wir diese Inhalte umgehend entfernen.
Haftung für Links
Unser Angebot enthält Links zu externen Webseiten Dritter, auf deren Inhalte wir keinen Einfluss haben. Deshalb können wir für diese fremden Inhalte auch keine Gewähr übernehmen. Für die Inhalte der verlinkten Seiten ist stets der jeweilige
 Anbieter oder Betreiber der Seiten verantwortlich. Die verlinkten Seiten wurden zum Zeitpunkt der Verlinkung auf mögliche Rechtsverstöße überprüft. Rechtswidrige Inhalte waren zum Zeitpunkt der Verlinkung nicht erkennbar.
Eine permanente inhaltliche Kontrolle der verlinkten Seiten ist jedoch ohne konkrete Anhaltspunkte einer Rechtsverletzung nicht zumutbar. Bei Bekanntwerden von Rechtsverletzungen werden wir derartige Links umgehend entfernen.
Urheberrecht
Die durch die Seitenbetreiber erstellten Inhalte und Werke auf diesen Seiten unterliegen dem deutschen Urheberrecht. Die Vervielfältigung, Bearbeitung, Verbreitung und jede Art der Verwertung außerhalb der Grenzen des Urheberrechtes bedürfen der schriftlichen Zustimmung des jeweiligen Autors bzw. Erstellers. Downloads und Kopien dieser Seite sind nur für den privaten, nicht kommerziellen Gebrauch gestattet.
Soweit die Inhalte auf dieser Seite nicht vom Betreiber erstellt wurden, werden die Urheberrechte Dritter beachtet.
 Insbesondere werden Inhalte Dritter als solche gekennzeichnet. Sollten Sie trotzdem auf eine Urheberrechtsverletzung aufmerksam werden, bitten wir um einen entsprechenden Hinweis. Bei Bekanntwerden von Rechtsverletzungen werden wir derartige Inhalte umgehend entfernen.
Name: Marcus Putschli
Telefonnummer: +49 (0)341.30 34 59 14
E-Mail: leipzig@e-dox.ag
Adresse: Maximilianallee 2, 04129 Leipzig
Unternehmensbezeichnung: e-dox AG#
Impressum Document Systems Magdeburg GmbH
Document Systems Magdeburg GmbH
 Akkreditierter Xerox Vertragspartner
 Lorenzweg 56
 39128 Magdeburg
Geschäftsführer : Marcus Putschli
 HRB 109646 Amtsgericht Stendal
Fon : 0391-635520
 Fax : 0391-6355230
 mail: info@xvp.de
Copyright, Konzeption, Layout & Produktion der Internetpräsentation und Verantwortlichkeit für Inhalte und Texte der Internetpräsentation: Document Systems Magdeburg GmbH, Lorenzweg 56, 39128 Magdeburg
Adresse
            
e-dox AG
Maximilianallee 2
04129 Leipzig
Tel: 0341 30 34 59 0`
    },
    {
      url: "https://www.e-dox.ag/unternehmen/",
      date: new Date("2025-06-05T20:18:49"),
      content: `Wir glauben, dass der richtige Einsatz von digitaler Technologie und agilen Methoden die Arbeitswelt so gestalten kann, dass Menschen wirksamer und zufriedener ihre tägliche Arbeit erledigen können. Gemeinsam digitale Arbeitswelten gestalten.        
Wie machen wir das?     

Zuhören   

Analysieren   

Verstehen

20 Jahre im Geschäft
Seit 2002 sind wir Vertragspartner der Xerox® GmbH. Wir haben schon Applikationen und Software für und mit unseren Kunden individuell entwickelt. Haben Meilensteine zur Digitalisierung, Automatisierung vieler kleiner und mittelständiger Unternehmen gemeinsam erklommen und freuen uns diese Erfahrung weiterzugeben.

200+ Kunden
Besonders kleine und mittelständige Unternehmen begleiten wir gerne auf dem Weg zur Digitalisierung. Unser Kundennetzwerk reicht von der Produktion, über den Immobiliensektor bis hin zu Einrichtungen öffentlicher Hand, von Steuerbüros und Kanzleien, sowie Bildungsstätten bis hin zu Bau- und Planungsunternehmen. Wir reichen gerne die Hand wenn sich dein Unternehmen verändern und weiterentwickeln will.

Susanne Krajan
Kundenservice MPS
Mail: susanne.krajan(at)e-dox.ag
Tel: 0341 30 34 59 12
`
    },
    {
      url: "https://www.e-dox.ag/leistungen/knoten-loesen-gefoerdert/",
      date: new Date("2025-06-05T20:18:49"),
      content: `WIR LÖSEN DEN KNOTEN IN DEINEN BETRIEBLICHEN ABLÄUFEN IN 3 MONATEN
  KI &amp; DIGITALISIERUNG VERSPRECHEN, BETRIEBLICHE ABLÄUFE ZU VEREINFACHEN. VIELE UNTERNEHMEN SCHEITERN JEDOCH AN DER KOMPLEXITÄT DIESER AUFGABE.
  WIR FÜHREN UNTERNEHMEN DURCH DEN WANDEL &#8211; INKLUSIVE DER UMSETZUNG.

  Staatliche Förderung für kleine und mittlere Unternehmen. Sprecht gerne mit den Firmen, denen wir schon geholfen haben:
  „Dank der Digitalisierung unserer Projektakten durch die e-dox AG haben wir jetzt schnellen und einfachen Zugriff auf alle wichtigen Brandschutzpläne. Die Ablage ist nicht nur GoBD-konform, sondern spart uns auch viel Zeit im täglichen Geschäft.“
  Brandschutzbüro Jürgen Hahn GmbH`
    }
  ]
});

//Insert into CompanyDBModel – valid (E-dox example)
db.CompanyDBModel.insertOne({
  _id: "96ee7900-c1a0-48d0-a2aa-301c50ce0aff",
  tax_no: "DE223921079",
  urls: {
      main: "https://www.e-dox.ag/",
      career: "https://example.com/",
      news: "https://www.e-dox.ag/blog/"
  },
  logo: "https://www.e-dox.ag/wp-content/uploads/2021/06/edoxLogo-e1601976916270.png",
  name: "e-dox AG",
  tags: [
    "Beratung",
    "Prozessverbesserung",
    "Digitalisierung",
    "Leipzig",
    "Magdeburg"
  ],
  description_long: "Die e-dox AG mit Sitz in Leipzig ist spezialisiert auf die Digitalisierung und Optimierung betrieblicher Abläufe in kleinen und mittleren Unternehmen. Als langjähriger Xerox®-Vertragspartner bietet e-dox Lösungen rund um Managed Print Services, Dokumentenmanagement und digitale Arbeitswelten. Dabei kombiniert das Unternehmen Technik, Software und agile Methoden, um Prozesse effizienter zu gestalten und Arbeitsumgebungen zu schaffen, die Menschen stärken. Ziel ist es, Unternehmen durch individuelle Beratung, Automatisierung und passende Technologien zukunftsfähig zu machen.",
  description_short: "e-dox AG löst den Knoten in deinem betrieblichen Abläufen in 3 Monaten. Der Digitalisierung hat e-dox AG sich verschrieben. Sie digitalisieren, automatisieren und gestalten. Für mehr Zeit für wertschöpfende Aufgaben.",
  use_cases: [
    {
      title: "Managed Print Services",
      description: "Ein Service, mit dem Druckkosten im gesamten Unternehmen verwaltet werden. Drucker sind zentral über das interne Netzwerk verbunden und Mitarbeiter loggen sich nach Bedarf und Recht an den jeweiligen Maschinen an. Vermeide Fehldrucke und unnütze Druckaufträge, um die Verbrauchskosten im Unternehmen niedrig zu halten. Mit unseren Managed Print Services sieht man genau, was und wieviel in Ihrem Unternehmen gedruckt wird. Durch Optimierung der Drucklandschaft an den richtigen Stellen spart man so Druckkosten in einer Spanne von 20 bis 50% jährlich und arbeitet gleichzeitig umweltfreundlicher.",
      references: []
    },
    {
      title: "Dokumentenmanagement",
      description: "Mitarbeiter verbringen viel Zeit damit, Dokumente zu verwalten und zu aktualisieren. Diese Zeit und Energie sollte eigentlich für wertschöpfende Aufgaben genutzt werden. Mit e-dox AG kann das Dokumentenmanagement auf einfache und effiziente Weise automatisiert werden, so dass man von all den Daten auch profitiert. Vor allem papierlastige Prozesse rund um Dokumente und deren Verwaltung lassen sich einfach und schnell digitalisieren und in einem Dokumentenmanagement verwalten. Erleichtere dir die Arbeit mit flexiblem Zugriff auf Dokumente und profitiere von einer schnelleren Reaktionsfähigkeit.",
      references: []
    },
    {
      title: "Multifunktionsgeräte und Officedrucker von Xerox",
      description: "e-dox AGs Hardware-Portfolio erleichtert den Arbeitsalltag im Unternehmen, egal ob im Büro oder in der Verwaltung. e-dox AG hat ein vielfältiges Angebot an Multifunktionsdruckern, Büromaschinen und vielen Peripheriegeräten mit denen sie dich und deinen digitalen Arbeitsplatz ausgestalten können. Genau nach Bedarf, Budget und im besprochenen Zeitrahmen.",
      references: []
    }
  ],
  references: [],
  contact: {
    contact_partner: "Marcus Putschli",
    street: "Maximilianallee",
    no: "2",
    zip: "04129",
    city: "Leipzig",
    phone: "03413034590",
    email: "leipzig@e-dox.ag",
    coordinates: {
                "lat": 51.3651,
                "lon": 12.3994
    }
  },
  last_update: new Date("2025-07-17T13:03:32"),
  key_facts: [
    "200+ Kunden",
    "20 Jahre im Geschäft",
    "Geschäftsprozesse digitalisieren",
    "Leipzig und Magdeburg"
  ]
});

//Insert into CompanyOverviewDBModel – valid (E-dox example)
db.CompanyOverviewDBModel.insertOne({
  _id: "96ee7900-c1a0-48d0-a2aa-301c50ce0aff",
  logo: "https://www.e-dox.ag/wp-content/uploads/2021/06/edoxLogo-e1601976916270.png",
  name: "e-dox AG",
  description: "e-dox AG löst den Knoten in deinem betrieblichen Abläufen in 3 Monaten. Der Digitalisierung hat e-dox AG sich verschrieben. Sie digitalisieren, automatisieren und gestalten. Für mehr Zeit für wertschöpfende Aufgaben.",
  location: {
    street: "Maximilianallee",
    no: "2",
    zip: "04129",
    city: "Leipzig",
    coordinates: {
                "lat": 51.3651,
                "lon": 12.3994
    }
  },
  tags: [
    "Beratung",
    "Prozessverbesserung",
    "Digitalisierung",
    "Leipzig",
    "Magdeburg"
  ]
});

//Sedenius Engineering GmbH example
//Insert into ExtractorDBResult – valid (Sedenius Engineering GmbH example)
db.ExtractorDBResult.insertOne({
  _id: "6e4434d0-4204-4a8b-a057-1184d3b4d65a",
  tax_no: "DE284267948",
  pages: [
    {
      url: "https://sedenius.com/",
      date: new Date("2025-06-05T20:38:32"),
      content: `Lösungen die verbinden.

Ihr Partner für
intelligente Systemintegration und datengetriebene Lösungen
in Mobilität und Logistik.
Jetzt kostenlos beraten lassen

Warum Datenanalyse unverzichtbar ist – Vom Reagieren zum Vorausdenken

Datenanalyse ist heute in vielen Branchen unverzichtbar, weil sie den entscheidenden Unterschied zwischen reaktivem Handeln und proaktivem Entscheiden macht. Hier sind die wichtigsten Gründe, warum Datenanalyse so wichtig ist – speziell auch im Kontext von Mobilität, Logistik und Industrie:

Fundierte Entscheidungen treffen:

Warum:
Anstatt auf Bauchgefühl zu setzen, bietet die Datenanalyse faktenbasierte Einblicke.

Beispiel:
In der Logistik kann die Analyse von Lieferzeiten und Engpässen helfen, Transportprozesse zu optimieren.

Nutzen:
Vermeidet Fehlentscheidungen, spart Kosten und verbessert die Prozessqualität.

Probleme frühzeitig erkennen (Predictive Quality):

Warum:
Anhand von Sensordaten lassen sich Unregelmäßigkeiten frühzeitig identifizieren, bevor Produktionsausfälle oder Qualitätsmängel entstehen.

Beispiel:
Eine Maschine zeigt erste Anzeichen von Verschleiß – die Datenanalyse löst automatisch eine Wartungsanfrage aus.

Nutzen:
Minimiert Ausfallzeiten und erhöht die Betriebssicherheit.

Prozesse effizient gestalten:

Warum:
Durch kontinuierliche Datenerfassung werden Prozessschwächen aufgedeckt.

Beispiel:
Dashboards zeigen sofort, wenn Produktionslinien langsamer laufen als üblich.

Nutzen:
Optimiert Ressourcen, spart Energie und Zeit.

Kosten senken und Ressourcen sparen:

Warum:
Daten zeigen auf, wo Ineffizienzen bestehen und welche Maßnahmen sinnvoll sind.

Beispiel:
Automatisierte Analysen berechnen den optimalen Energieverbrauch von Maschinen.

Nutzen: Nachhaltigere Produktion und geringere Betriebskosten.

Wettbewerbsvorteil sichern:

Warum:
Wer seine Daten versteht, erkennt Marktentwicklungen schneller als die Konkurrenz.

Beispiel:
Kundenverhalten analysieren und Trends früh erkennen – das ermöglicht eine flexible Produktionsplanung.

Nutzen:
Höhere Marktanpassungsfähigkeit und stärkere Kundenbindung.

Risiken minimieren:

Warum:
Datenbasierte Modelle können Risiken frühzeitig vorhersagen und Gegenmaßnahmen empfehlen.

Beispiel:
In der Mobilität zeigt die Analyse von Fahrzeugdaten auf, wann Systeme ausfallen könnten.

Nutzen:
Vermeidung von Zwischenfällen und Steigerung der Zuverlässigkeit.
Unser Portfolio

Fortschritt beginnt mit den richtigen Lösungen.
Dashboards –
Daten im Blick

Behalten Sie Ihre KPIs im Blick – mit individuell abgestimmten Dashboards, die klare Einblicke in Ihr Prozess liefern.
Mehr Informationen
Mobile Robotik – Prozesse automatisieren

Autonome agierende Systeme reduzieren manuelle Eingriffe und verbessern Ihre Wertschöpfungsprozesse.
IoT & Eingebettete Systeme–
Intelligente Vernetzung

Verbinden Sie Ihre Anlagen mit Echtzeitdaten und smarter Vernetzung – für maximale Effizienz.
Automatisierung –
Effizienz steigern

Optimieren Sie Produktion und Qualität durch gezielte Automatisierung und durch Einsatz von Robotik.
Retro-Fit –
Modernisierung

Modernisieren Sie Ihre Anlagen mit smarter Technologie, um Effizienz zu steigern und Kosten zu senken.
Sensordatenverarbeitung für autonome Fahrzeuge

Holen Sie das Beste aus Ihrem Produkt heraus – mit individueller Hardware und perfekt integrierter Software.
Erfolgreiche Projekte, zufriedene Kunden
Unsere Referenzen

Erfahren Sie, wie wir Unternehmen dabei geholfen haben, durch innovative Lösungen Ressourcen einzusparen.
Sedenius Model Car
CAN-Gateway (Industrie) Prototype
absolut 1
Absolut 2
Autonome Transportfahrzeuge in der Mikrologistik
Autonomous Air Navigation with 3D Maps
Kunden & Partner

Nahmhafte und internationale Firmen setzen auf die Dienstleistungen und Produkte von Sedenius Engineering. Sehen Sie hier einen kleinen Ausschnitt:
Über uns und unser Team
Andreas Amann
Geschäftsführer (Vertrieb)

andreas.amann@sedenius.com

+49 163 209 1029
„Innovation ist der Motor unseres Fortschritts. Ich ermutige unser Team, kreativ zu denken und kontinuierlich nach Fortschritten zu streben, um die besten Lösungen für Sie zu entwickeln."
„Nachhaltige Lösungen sind für mich besonders wichtig. Ich bin der Überzeugung, dass langfristige Zusammenarbeit Hand in Hand mit wirtschaftlichen Erfolgt – auf beiden Seiten – einhergeht . „

Marcel Graef
Geschäftsführer (Technologie)

marcel.graef@sedenius.com

+49 176 709 747 39
„Für Mich stehen Sie im Mittelpunkt all unseres Handelns. Mein Ziel ist es, stets mit Ihnen bis zum Kern der Herausforderung vorzudringen und Sie zu verstehen.“

„Ein kontinuierliches Validieren und aktives Einholen von Kundenfeedback liegt mir am Herzen. Ich möchte so sicherstellen, dass unsere Lösungen nicht nur fundiert, sondern auch passgenau auf Ihre Bedürfnisse abgestimmt sind.“

Seit 2012 gestalten wir innovative Lösungen für Mobilität, Logistik und Industrie. Mit einem erfahrenen Team aus Ingenieuren und Softwareentwicklern setzen wir Projekte um, die technische Exzellenz mit praktischen Lösungen verbinden.
Unser Team:

Wir sind ein Team aus kreativen Köpfen, Ingenieuren und Entwicklern, die sich dafür einsetzen, Ihre Projekte erfolgreich umzusetzen.

Haben Sie Fragen oder möchten Sie ein Projekt starten? Kontaktieren Sie uns und lernen Sie unser Team kennen.“
Jetzt Kontakt aufnehmen

Machen Sie den ersten Schritt – wir kümmern uns um den Rest!
kostenloses Beratungsgespräch vereinbaren
Kontakt

Haben Sie Fragen oder möchten Sie ein Projekt starten? Wir sind für Sie da!

Kontaktieren Sie uns noch heute, um Ihre Ideen zu besprechen, einen Beratungstermin zu vereinbaren oder einfach Hallo zu sagen. Wir freuen uns darauf, von Ihnen zu hören!

+49 341 602478-90
info@sedenius.com
04159 Leipzig, Bitterfelderstraße 7-9`
    },
    {
      url: "https://sedenius.com/index.php/dashboards/",
      date: new Date("2025-06-05T20:38:32"),
      content: `Dashboards
Dashboards
Daten im Blick behalten, Entscheidungen optimieren

In einer Welt voller Daten ist der richtige Überblick entscheidend. Mit unseren individuell entwickelten Dashboards behalten Sie jederzeit die Kontrolle über Ihre wichtigsten Kennzahlen. Wir helfen Ihnen, komplexe Daten verständlich und übersichtlich darzustellen – in Echtzeit, interaktiv und exakt auf Ihre Anforderungen zugeschnitten.
Daten sichtbar machen – Effizienz steigern

Unsere Dashboards transformieren Ihre Rohdaten in aussagekräftige Visualisierungen. Ob Energieverbrauch, Maschinenauslastung oder betriebswirtschaftliche KPIs – wir liefern Ihnen maßgeschneiderte Lösungen, die Ihnen helfen, schnellere und fundiertere Entscheidungen zu treffen.
Vorteile unserer Dashboards:
Echtzeit-Daten

Immer aktuelle Informationen auf einen Blick
Individuelle Anpassung

Passend für Ihr Unternehmen und Ihre Prozesse
Interaktive Visualisierungen

Intuitive Bedienung und tiefere Einblicke
Integration in bestehende Systeme

Nahtlose Anbindung an Ihre Datenquellen
Geräteübergreifend nutzbar

Zugriff von überall, auf Desktop oder Mobilgerät
Unsere Expertise – Ihr Vorteil


Mit unserer Erfahrung in Datenanalyse, Automatisierung und Digitalisierung entwickeln wir Dashboards, die nicht nur Informationen liefern, sondern wertvolle Erkenntnisse schaffen. Egal ob für produzierende Unternehmen, Energieoptimierung oder Unternehmenssteuerung – wir bringen Ihre Daten auf den Punkt.

Lassen Sie uns gemeinsam Ihre Daten sichtbar machen – für eine bessere Zukunft Ihrer Entscheidungen.
Unsere Technologien

Wir setzen Grafana zur Visualisierung ein. Ein Open-Source-System zur Erstellung aussagekräftiger und ansprechender Dashboards.

Für individuelle Anpassungen ( z.B. Auswertungen und Anbindungen) nutzen wir gerne Node-RED für die grafische Programmierung oder klassische Programmiersprachen wie Python und C++.

Zum Speichern von Daten greifen wir häufig auf Datenbanken wie InfluxDB PostgreSQL, aber auch auf MariaDB und Microsoft-SQL-Server zurück.

Der Datenaustausch zwischen verschiedenen Systemen erfolgt individuell. Als gemeinsame Schnittstelle versuchen wir MQTT zu verwenden.

Machen Sie den ersten Schritt – wir kümmern uns um den Rest!
kostenloses Beratungsgespräch vereinbaren
Kontakt

Haben Sie Fragen oder möchten Sie ein Projekt starten? Wir sind für Sie da!

Kontaktieren Sie uns noch heute, um Ihre Ideen zu besprechen, einen Beratungstermin zu vereinbaren oder einfach Hallo zu sagen. Wir freuen uns darauf, von Ihnen zu hören!

+49 341 602478-90
info@sedenius.com
04159 Leipzig, Bitterfelderstraße 7-9`
    },
    {
      url: "https://sedenius.com/index.php/imprint/",
      date: new Date("2025-06-05T20:38:32"),
      content: `Imprint
Responsible for the content of these pages:

Sedenius Engineering GmbH
Bitterfelderstraße 7-9
D – 04129 Leipzig

Managing Director: Andreas Amann Dipl.-Inf.(FH) & Marcel Graef (M.Sc.)

Tel.: +49(0) 341 602478 – 90
E-Mail: info [@] sedenius.com

Register court: Local court Leipzig
Register number: HRB 29953

Ust-IdNr.: DE284267948
D-U-N-S: 342650854
Responsible for design and programming:

Sedenius Engineering GmbH
Bitterfelderstraße 7-9
D – 04129 Leipzig
Copyright:

The layout of the homepage, the graphics and images used and all content are protected by copyright. All rights of reproduction and distribution by means of special processes (e.g. data processing, data carriers and data networks), even in part, are reserved by the operator or the respective author.

Legal notice and liability notice: All information serves for personal information – a commercial use of the editorial descriptions/structuring as well as the use of applications on other servers than that of the operator is permitted only with express permission of the authors. No liability is assumed for errors in the text or incorrect links. The respective operators are responsible for the contents of the offers found. A commercial use of the data is not permitted, as for example for the structure of own search systems and services and/or directories of any kind. In addition, the automatic readout of data by software is prohibited.
Disclaimer of liability:

The author assumes no liability for the topicality, correctness, completeness or quality of the information provided. Liability claims against the author relating to material or immaterial damage caused by the use or non-use of the information provided or by the use of incorrect or incomplete information are excluded, unless there is evidence of wilful intent or gross negligence on the part of the author. All offers are subject to change and non-binding. The author expressly reserves the right to change, supplement or delete parts of the pages or the entire offer without prior notice or to discontinue publication temporarily or permanently.
References and links:

The author is not responsible for any contents linked or referred to from his pages – unless he has full knowlegde of illegal contents and would be able to prevent the visitors of his site from viewing those pages. The author hereby expressly declares that at the time the links were created, no illegal content was recognisable on the linked pages. The author has no influence whatsoever on the current and future design, content or authorship of the linked pages. The author therefore expressly distances himself from all contents of all linked pages that have been changed since the link was created. This statement applies to all links and references set within the author’s own website as well as to third-party entries in guest books, discussion forums, link directories, mailing lists and in all other forms of databases set up by the author to which external write access is possible. For illegal, incorrect or incomplete contents and in particular for damages arising from the use or non-use of such information, the provider of the page to which reference is made is solely liable, not the party who merely refers to the respective publication via links.
Data Protection & Privacy:

If the opportunity for the input of personal or business data (email addresses, name, addresses) is given, the input of these data takes place voluntarily. The use and payment of all offered services are permitted – if and so far technically possible and reasonable – without specification of any personal data or under specification of anonymized data or an alias. The use of published postal addresses, telephone or fax numbers and email addresses for marketing purposes is prohibited, offenders sending unwanted spam messages will be punished. We expressly reserve the right to take legal action against senders of so-called spam mails who violate this prohibition.
Legal validity of this exclusion of liability:

This disclaimer is to be regarded as part of the internet publication which you were referred from. If sections or individual terms of this statement are not legal or correct, the content or validity of the other parts remains uninfluenced by this fact.`

    },
    {
      url: "https://sedenius.com/index.php/privacy-policy/",
      date: new Date("2025-06-05T20:38:32"),
      content: `Data Protection Policy

Thank you very much for your interest in our company. On this page you will find information about the handling of your personal data when you visit our website. In order to provide the functions and services of our website, it is necessary for us to collect personal data about you. Below we explain what information we collect about you, what it is necessary to do so for, and what rights you have with respect to your information. 

Responsible for the processing of personal data on this website is (see imprint):

Sedenius Engineering GmbH
Bitterfelderstraße 7-9
D – 04129 Leipzig
Tel.: 0341 602478-90
E-Mail: legal.information@sedenius.com

If you have any questions regarding data protection, you can also contact our data protection officer at any time.
Informational use:

If you use this website without transmitting data to us in any other way (e.g. by registration or use of the contact form), we collect technically necessary data, which is automatically transmitted to our server, among other things:

    IP-Address
    Date and time of the request
    Content of the request
    Access status/HTTP status code
    Browsertype
    Language and version of the browser software
    Operating system

This is technically necessary in order to display our website to you. We also use the data to guarantee the security and stability of our website. The legal basis for the survey is Art. 6 para. 1 lit. f DS-GVO.
Use of cookies:

We use cookies to facilitate and improve the use of our website. Cookies are text information that is stored on a computer when you visit a website via the web browser. This serves to recognise a session, for example when logging in permanently to a website or when using the shopping basket function of an online shop.

Most web browsers automatically accept cookies. You can delete saved cookies at any time via the settings of your web browser. You can also adjust the settings of your web browser so that no cookies are saved. In this case, not all functions of our website may be available.
Data collection, processing purpose and legal basis:

When a contract is concluded, we collect personal data about you. This concerns for example first and last name, address, e-mail address or telephone number. We use these data exclusively for the fulfilment of our obligations from the contract with you. For example, we use your address to send you the goods ordered, or your e-mail address to contact you.

The legal basis for the processing of your personal data is the fulfilment of the contract with you pursuant to Art. 6 para. 1 lit. b DSGVO. If you also give your consent, the additional legal basis is Art. 6 Para. 1 lit. a DSGVO.
Data Transfer to Order Processors:

For processing, we make use of auxiliary persons, especially in the area of IT. As so-called contract processors, they process your data for us and are obliged to handle the data with care. Such order processing exists, for example, when we store data in an external computer centre. We use such service providers in these areas:

    IT
    Telecommunications
    Sales

Further Information regarding Data transmissions:

We transmit personal data to external parties in order to fulfil our contractual or legal obligations. We are required by law to transfer data to government authorities, e.g. tax authorities, supervisory authorities and law enforcement agencies. When transferring data to external bodies in third countries, i.e. outside the EU or the EEA, we ensure that these bodies treat your personal data with the same care as within the EU or the EEA. We only transfer personal data to third countries where the EU Commission has confirmed an adequate level of protection or where we ensure the careful handling of personal data through contractual agreements or other appropriate guarantees.
Storage period:

We only process and store your personal data for as long as is necessary to fulfil our contractual obligations towards you. Your data will be blocked or deleted once our contractual obligations have ceased to apply.

In addition, there may be legal storage obligations, for example commercial or fiscal storage obligations (e.g. Commercial Code, Tax Code). If such storage obligations exist, we block or delete your data at the end of these storage obligations.
Your rights:

Here you will find your rights regarding your personal data. Details can be found in Articles 15-21 of the Basic Data Protection Regulation.

    Right to information
    You may request confirmation as to whether we process any personal data that concerns you. If this is the case, you can request information about this personal data as well as further information, e.g. the processing purposes, the recipients and the planned duration of storage or the criteria for determining the duration.
    Right to rectification and completion
    You may request the correction of inaccurate data. Taking into account the purposes of processing, you may request the completion of incomplete data.
    Right to cancellation („right to be forgotten“)
    You can demand deletion if processing is not necessary. This is the case, for example, if your data is no longer necessary for the original purposes, if you have withdrawn your declaration of consent under data protection law or if the data has been unlawfully processed.
    Right to limitation of processing
    You can request the restriction of processing, e.g. if you are of the opinion that the personal data is incorrect.
    Right to data transferability
    You have the right to receive your personal data in a structured, common and machine-readable format.
    Right of objection
    You may object to the processing of certain personal data concerning you at any time for reasons arising from your particular situation. In the case of direct marketing, you may at any time object to the processing of personal data concerning you for the purposes of such advertising, including profiling in so far as it is linked to such direct marketing.
    Right to revoke your data protection consent
    You can revoke your consent to the processing of your personal data at any time with effect for the future. However, the legality of the processing carried out until the revocation is not affected by this.

You can also file a complaint with a data protection supervisory authority at any time, for example if you believe that the data processing does not comply with data protection regulations.
Application Opportunity:

You can apply on our website or by e-mail. When you apply, we collect and store the data that you enter in the input mask or that you send us by e-mail. We process your data only for the purpose of processing your application. Your data will not be passed on to third parties. The legal basis for the processing is Art. 6 para. 1 lit. b DS-GVO. If we cannot offer you a position, we will store your data for a maximum of 6 months after the end of the application process.
Contact Form:

On our website you can enter personal data via a contact form. When you use the contact form, we collect and store the data you enter in the input mask (e.g. last name, first name, e-mail address). A passing on to third parties does not take place. In the case of consent, the legal basis for processing is Art. 6 Para. 1 lit. a DS-GVO. If your request serves to prepare the conclusion of a contract, Art. 6 para. 1 lit. b DS-GVO is an additional legal basis. We use the data exclusively to process and answer your request.
Google Analytics:

We use Google Analytics to analyse and improve the use of our website.

Google Analytics is a web analytics service provided by Google Inc. („Google“). Google Analytics uses „cookies“, which are text files placed on your computer, to help the website analyze how users use the site. The information generated by the cookie about your use of the website will generally be transmitted to and stored by Google on servers in the United States. However, if IP anonymisation is activated on this website, your IP address will be shortened by Google in advance within member states of the European Union or in other signatory states to the Agreement on the European Economic Area. Only in exceptional cases will the full IP address be transmitted to a Google server in the USA where it will be shortened. On behalf of the operator of this website, Google will use this information to evaluate your use of the website, to compile reports on website activity and to provide other services relating to website activity and internet usage to the website operator. The legal basis for the processing of data with the help of Google Analytics is Art. 6 para. 1 lit. f DS-GVO. The IP address transmitted by your browser within the scope of Google Analytics is not combined with other Google data.

We use Google Analytics with the extension „_anonymizeIp()“. This shortens the IP addresses (so-called IP masking). A reference to certain persons can thus be excluded. Google participates in the EU-US Privacy Shield, https://www.privacyshield.gov/EU-US-Framework. This ensures an adequate level of data protection even in the exceptional cases in which Google transfers personal data to the USA.

Informationen über Google: Google Dublin, Google Ireland Ltd., Gordon House, Barrow Street, Dublin 4, Irland, Fax: +353 (1) 436 1001

Learn more about Google’s Terms of Use:

    www.google.com/analytics/terms/de.html
    Telecommunications
    www.google.com/intl/de/analytics/privacyoverview.html

Using Google Fonts

We use Google Fonts on our website. This allows us to incorporate certain fonts into our website. These fonts are provided by Google on servers in the United States. When you visit our website, the visitor’s web browser establishes a direct connection to these servers. Among other things, the IP address of the visitor is transmitted to Google and stored there. Google participates in the EU-US Privacy Shield: www.privacyshield.gov/EU-US-Framework

Weitere Informationen über Google: Google Inc., 1600 Amphitheater Parkway, Mountainview, Kalifornien 94043, USA

Learn more about Google’s privacy practices:

https://www.google.com/policies/privacy

You may refuse the use of cookies by selecting the appropriate settings on your browser, however please note that if you do this you may not be able to use the full functionality of this website. You can also prevent Google from collecting the data generated by the cookie and related to your use of the website (including your IP address) and Google from processing this data by downloading`
  },
  {
      url: "https://sedenius.com/index.php/sedenius-110-rc-model-car/",
      date: new Date("2025-06-05T20:38:32"),
      content: `Sedenius 1:10 RC Model Car
Die perfekte Entwicklungsplattform für Forschung und Lehre
Sedenius RC Model Car Platform

Unser Sedenius 1:10 RC Model Car wurde speziell für Universitäten, Forschungseinrichtungen und Entwicklerteams entwickelt, die an autonomen Fahrsystemen, Fahrerassistenzsystemen und innovativen Steuerungslösungen arbeiten. Mit seiner Kombination aus präziser Hardware und flexibler ROS2-Integration bietet es eine ideale Basis, um Algorithmen praxisnah zu entwickeln und zu testen.
Warum das Sedenius Model Car?
Plug & Play mit ROS2

Mit vorinstallierter ROS2-Umgebung können Sie direkt starten. Konzentrieren Sie sich auf die Entwicklung und nicht auf die Konfiguration.
Umfangreiche Sensorik

Das Fahrzeug ist mit einer hochwertigen Sensorik ausgestattet, darunter:

High-Performance Computing

Der leistungsstarke NVIDIA Jetson Orin Nano ermöglicht Echtzeitverarbeitung und -steuerung, ideal für rechenintensive Anwendungen wie KI-Modelle und SLAM-Algorithmen.
Realistische Steuerung

Mit einem maßstabsgetreuen Design und präzisen Steuerungsmöglichkeiten (Brushless-Motor, Servos) simuliert unser RC Model Car echte Fahrsituationen – perfekt für Innen- und Außenumgebungen.
Die perfekte Entwicklungsplattform für Forschung und Lehres 
Anwendungsbereiche

    Entwicklung und Test von Algorithmen für autonomes Fahren
    Erforschung und Lehre in den Bereichen Robotik und Fahrzeugtechnik
    Forschung zu Umwelt- und Hinderniserkennung
    Integration und Test neuer Sensor- und Steuerungstechnologien
    Entwicklung im Themengebiet der Teleoperation

Erfolgsgeschichten

Das Sedenius Model Car wird bereits von Universitäten und Forschungszentren genutzt, um innovative Technologien voranzutreiben. Ein aktuelles Beispiel ist die Zusammenarbeit mit der HTWK Leipzig, die unsere Plattform in ihre Forschung integriert hat.
Lieferumfang

    Sedenius 1:10 RC Model Car (inkl. Sensorik und Steuerung)
    Vorinstallierte ROS2-Umgebung
    LiPo-Akku (5500 mA)
    Benutzerhandbuch
    Netzteil für den stationären Betrieb

Haben wir Ihr Interesse geweckt ?

Kontaktieren Sie uns noch heute, um mehr über das Sedenius 1:10 RC Model Car zu erfahren oder eine Produktdemo zu vereinbaren!

E-Mail: sales@sedenius.com
Treten Sie mit Uns in Kontakt `
    },
    {
      url: "https://sedenius.com/index.php/can-gateway-industrie-prototyp/",
      date: new Date("2025-06-05T20:38:32"),
      content: `CAN-Gateway (Industrie) Prototyp
Verbindung und Optimierung von CAN-Netzwerken
CAN-Gateway (Industrie)

Problemstellung

In vielen Bereichen, insbesondere in der Industrieautomation, Automotive, Medizintechnik und der erneuerbaren Energien, bestehen komplexe CAN-Netzwerke, die nicht immer direkt miteinander kompatibel sind. Im Alltag ergeben sich folgende Herausforderungen:

  Hohe Buslast: CAN-Netzwerke sind oft überlastet, da zu viele Nachrichten gleichzeitig gesendet werden.
  Physische Entkopplung fehlt: Störungen oder Manipulationen (z. B. durch Vandalismus oder elektromagnetische Störungen) können das gesamte Netzwerk beeinträchtigen.
  Unflexible Topologie: Klassische CAN-Netzwerke nutzen meist eine Bus-Topologie. Für viele Anwendungen wäre ein Stern-Netzwerk oder ein intelligentes Routing vorteilhafter.

Lösung:

Entwicklung einer individuellen Platine, basierend auf einem STM32, die ein hochflexibles CAN-Gateway ermöglicht.

  Echtzeitbetriebssystem (RTOS) zur stabilen, erweiterbaren Softwarestruktur.
  Flexible CAN-Nachrichtenfilter zur Reduzierung der Buslast.
  Physische Entkopplung von Netzwerken zur Erhöhung der Ausfallsicherheit.
  Routing-Funktionalität zur flexiblen Gestaltung von CAN-Netzen.

Anwendungsbereiche
Fabrikautomatisierung & Industrie 4.0

  Jeder Produktionsbereich (Abteilung, Maschinenzelle, Halle) erhält einen eigenen CAN-Bus.
  Reduzierung der Buslast: Das CAN Gateway verbindet die Busse selektiv miteinander, um Daten gezielt weiterzuleiten. Durch Filterung irrelevanter Nachrichten auf lokaler Ebene, sodass nur notwendige Daten weitergeleitet werden.
  Sicherheit & Stabilität erhöhen:
    Physische Trennung der CAN-Segmente zur Reduzierung von Störungen oder Manipulationen.

Medizintechnik & Krankenhausnetzwerke

  Kommunikation zwischen medizinischen Geräten z.B. CAN-basierte Infusionspumpen oder Beatmungsgeräte lassen sich in einer stabilen Netzwerkstruktur verbinden.
  Nachrichtenfilter für Echtzeitdaten: Sicherstellung, dass nur relevante Informationen übermittelt werden, um Verzögerungen im System zu vermeiden.

Erneuerbare Energien & Energiemanagement

  Verbindung von Batteriemanagementsystemen (BMS): Mehrere Batteriesysteme lassen sich sicher in ein Gesamtnetzwerk integrieren.
  CAN-Datenrouting zwischen Wechselrichtern & Ladecontrollern:
  Effiziente Steuerung von Energieflüssen ohne direkte Busüberlastung.

Automotive & Nutzfahrzeugindustrie

  Simulieren, Filtern und Routen von CAN-Nachrichten, um verschiedene Steuergeräte gezielt zu testen.
  Trennung von internen Fahrzeugbussen und externen Diagnosenetzwerken zur besseren Datensicherheit.
  Nachträgliche Integration von Zusatzsteuergeräten ohne Überlastung des Hauptnetzwerks, z.B. Anbaugeräte oder Telemetrieeinheiten

Warum unser CAN-Gateway ?

  Hochflexibel – Anpassung der Software an spezifische Anforderungen möglich.
  Zukunftssicher – Erweiterbarkeit durch RTOS und flexible Routing-Regeln.
  Sicher & zuverlässig – Filterung und physische Trennung von Netzwerken für höhere Störsicherheit.
  Einfache Integration – Kein überflüssiger Overhead durch Cloud-Anbindung, direkter Zugriff auf CAN-Daten.

Dieses CAN Gateway bietet eine leistungsfähige, kompakte und einfach zu implementierende Lösung für verschiedene Branchen und Anwendungen!
Haben wir Ihr Interesse geweckt ?

Kontaktieren Sie uns noch heute, um mehr über das Projekt und die Einsatzgebiete zu erfahren!

E-Mail: sales@sedenius.com
Treten Sie mit Uns in Kontakt`
    },
    {
      url: "https://sedenius.com/index.php/automated-bus-shuttle-in-leipzig/",
      date: new Date("2025-06-05T20:38:32"),
      content: `Automated Bus Shuttle in Leipzig
ABSOLUT – Automated Bus Shuttle in Leipzig
ABSOLUT – Automated Bus Shuttle in Leipzig

The ABSOLUT project aims to develop a self-organizing bus shuttle between the Leipzig Exhibition Area and the BMW main gate, which advances innovative approaches to automated driving in public transportation.
Innovations for Automated Public Transportation

Within the framework of the ABSOLUT project, a highly automated, demand-driven public transportation solution was designed and tested. The overall system encompassed all components of the value chain, from booking and information apps to a control center with deployment planning and pooling, to self-driving shuttles. The technology demonstration took place on a specially prepared test track, with safety drivers in the bus securing the driving functions. The ABSOLUT project focused specifically on the development of a self-organizing bus shuttle between the Leipzig Exhibition Area and the BMW plant. Here, innovative approaches to automated driving in public transportation were advanced, comparable to the ADAM project for autonomous flight navigation. The emphasis was on integrating automated driving technologies in urban and suburban traffic areas.

Within the framework of the ABSOLUT project, a highly automated, demand-driven public transportation solution was designed and tested. The overall system encompassed all components of the value chain, from booking and information apps to a control center with deployment planning and pooling, to self-driving shuttles. The technology demonstration took place on a specially prepared test track, with safety drivers in the bus securing the driving functions. The ABSOLUT project focused specifically on the development of a self-organizing bus shuttle between the Leipzig Exhibition Area and the BMW plant. Here, innovative approaches to automated driving in public transportation were advanced, comparable to the ADAM project for autonomous flight navigation. The emphasis was on integrating automated driving technologies in urban and suburban traffic areas.
Development of a Comprehensive Concept for Automated Shuttle Traffic

Expanding the existing test field was another component of the project, alongside vehicle development. Comprehensive improvements were made to test the functionalities of the automated shuttle in various scenarios. Vehicle development focused on an advanced automated shuttle equipped with special sensors. This ensures safe maneuvers and recognition of differently equipped vehicles. By digitally mapping the urban and suburban traffic environment, precise data is collected. These serve as the basis for the development and integration of automated driving functions, enabling safe navigation in public transportation. The created georeferenced 3D maps contain necessary information for automated bus navigation and serve as planning for optimal route planning. The impressive demonstration of autonomous bus trips illustrated all essential aspects of the project. This underscores the performance of the developed technologies and marks an important milestone in the progressive automation of public transportation.
Positive Impacts on Automated Public Transportation

The use of the developed technologies in ABSOLUT will accelerate the deployment of automated buses, make approval for operation more predictable, and lay the foundation for future services in the field of automated public transportation. ABSOLUT thus supports the progressive development of the urban transportation market and contributes to the establishment of innovative mobility solutions.
Focus Areas of Sedenius
Record und Replay System

The developed ROS-based Record and Replay System combines essential functions for capturing and utilizing test data. Software components were developed to accurately record and analyze data. The aggregated data is stored structured with precise timestamps. Synchronization with GNSS timestamps maintains temporal accuracy. Powerful software components enable convenient control of display configuration and visualization. Finally, the system allows playing back recorded data in open-loop operation for comprehensive analysis and demonstration.
Object Detection Analysis Methods

The developed object detection analysis method undergoes a structured process to ensure essential functions for precise data capture and effective use. Convolutional Neural Network-based detection and classification of objects were developed with a clear focus on the performance and quality of the detected, classified objects.
Sensor Data Fusion

In the first preprocessing step, the processing of the different detection results into a unified, structured object format takes place. Subsequently, sensor data synchronization is performed to achieve a unified reference system both spatially and temporally. Data plausibility is a critical step, answering the question of which sensor delivers which results with what quality under which scenarios. Data fusion into a final data object was carried out considering requirements, rules, data formats, and specifications. The entire data fusion processing chain was evaluated on suitable datasets.
Local Dynamic Map – Environment Model

The LDM provided a structured machine-processed representation of a local environmental map with precise positioning and orientation of the detected objects. The visualization of the LDM includes displaying available map information as well as plotting the fused detection objects. Regions of interest (ROIs) and confidences are considered here. Defined areas as well as safety-relevant information are displayed to provide supportive data for decision-making to the safety driver.
Validation of AD Functions

The creation and variation of scenarios form the beginning, with functional as well as logical and concrete scenarios developed for worst-case analysis. Simulation and virtualization were carried out, among other methods, by using virtual data. The validation process was partially automated to ensure efficient execution. After the simulations, a meaningful report provides information on all relevant details of the (re-)simulation results.
Fact sheet
Table with the facts
Consortium leader	Leipziger Verkehrsbetriebe (LVB) GmbH
Funding	Bundesministerium für Wirtschaft und Energie (BMWi), Strategisches Einzelprojekt „IKT für Elektromobilität III“
Term	01.01.2019 – 31.12.2021 (Extension until 30.11.2022)
Budget	Total volume ca. 15 Mio. €
Project partner	In the ABSOLUT consortium of industry, local authorities and research, the Leipzig partners EASY ApiOmat GmbH, BitCtrl Systems GmbH, glts-cotech GmbH, Leipziger Verkehrsbetriebe (LVB) GmbH, the City of Leipzig’s Transport and Civil Engineering Office and Virtence GmbH worked closely with other partners from Saxony, such as Dresden University of Technology, IAV GmbH, FSD Fahrzeugsystemdaten GmbH and INAVET GmbH.
The associated partners Leipziger Messe GmbH and BMW Group Werk Leipzig supported the project from a user perspective.

Machen Sie den ersten Schritt – wir kümmern uns um den Rest!
kostenloses Beratungsgespräch vereinbaren
Kontakt

„Haben Sie Fragen oder möchten Sie ein Projekt starten? Wir sind für Sie da! Kontaktieren Sie uns noch heute, um Ihre Ideen zu besprechen, einen Beratungstermin zu vereinbaren oder einfach Hallo zu sagen. Wir freuen uns darauf, von Ihnen zu hören!“

+49 341 602478-90
info@sedenius.com
04159 Leipzig, Bitterfelderstraße 7-9 `
    },
    {
      url: "https://sedenius.com/index.php/absolut-2-shuttle-bus-mit-teleoperation/",
      date: new Date("2025-06-05T20:38:32"),
      content: `ABSOLUT 2 – Shuttle Bus mit Teleoperation
ABSOLUT 2 – Bus Shuttle with Teleoperation

The follow-up project builds on the experiences and results of the previous project ABSOLUT and focuses on the central challenge of replacing the safety driver in the vehicle with a stationary Technical Supervisor (TS) – also known as Teleoperator – in a control center in accordance with the requirements of the Autonomous Driving Law (GAF). The main goal is to provide the necessary infrastructure for remote vehicle access while realizing the necessary interfaces between the various system components (including vehicle, control center, infrastructure).

These measures are intended to create the possibility for one person to monitor and operate multiple vehicles simultaneously. This allows for efficient scaling and broader application of automated public transportation, resulting in economic value. Thus, the project aims to elevate the technology to a level where a more comprehensive integration of autonomous vehicles into public transportation is possible while ensuring compliance with safety standards according to legal requirements.
Sedenius Focus Areas
Vehicle AD Representation for the TS / Teleoperator (TO)

Continuous transmission of the environmental model to the control center and the TS/TO ensures a representation of infrastructure objects in the graphical user interface (GUI) of the Teleoperator (TS/TO) . Relevant information about the vehicle’s surroundings is transmitted to the control center in real-time and represented in the Teleoperator (TS/TO) GUI. Additionally, the transmission of situational understanding to the control center for Teleoperator (TS/TO) allows for a representation of relevant parts of the Automated Driving System (ADS) in the application for the Teleoperator (TS/TO) . This includes continuous updating of information about the vehicle’s state and its surroundings (environmental model, maneuver interface, robust layers).
Prototypical Maneuvers through Maneuver Configuration and approval, incl. Tests

An interactive environmental model with a user interface in the ABSOLUT test field enables the configuration, transmission, and execution of maneuvers. An interactive environmental model is created, allowing for the control of the vehicle in the ABSOLUT test field. The development of a maneuver interface considers latencies in the transmission path via drive-by-wire. This includes monitoring the transmission path, providing feedback on transmission quality to the user interface, and feedback from the control component to the user interface. For indirect maneuvers, a safe trajectory is created and implemented by an underlying driving function. This enables the realization of safe maneuvers where the driving function ensures safe execution.
Development of a Maneuver Interface

The development of the maneuver interface focuses on various aspects. The definition of the vehicle-side interface as well as the determination of requirements for the Teleoperator (TS/TO) workstation and communication form the fundamental cornerstones. Besides implementation, the aspect of universality of the interface needs to be considered, and various stakeholders should be integrated into the definition process to incorporate their requirements.
Vehicle Fallback Layer with Maneuver Plausibility

Continuous monitoring of the vehicle’s surroundings is crucial. This involves the development and testing of an algorithm for efficient environmental perception, including a targeted selection of collision-relevant objects. Intention and motion prediction of objects is based on a comprehensive understanding of the current situation. This includes determining key data for evaluating collision risks and restricting maneuver primitives based on these insights.The implementation of path-following control involves translating the trajectory into longitudinal and lateral control. Collision-free paths and trajectories are planned considering dynamic objects within the maneuver corridor. Additionally, the design and implementation of a following control encompass continuous state monitoring and system plausibility. Integration of test functions allows for gradual autonomous commissioning, while defined test scenarios enable the validation of algorithms and the definition of metrics for evaluating control algorithms. Redundant collision avoidance focuses on reducing the environmental model and generating trajectories to transition the vehicle into a minimally risky state. Robust control algorithms are designed and implemented, and test scenarios validate the algorithms. Metrics are defined with a focus on risk minimization.
Fact sheet
Funding	Bundesministerium für Wirtschaft und Klimaschutz (BMWK), Strategisches Einzelprojekt „IKT für Elektromobilität 5“
Term	01.10.2023 – 30.09.2026
Project partner	ANavS Gmbh, BitCrtl Systems GmbH, FSD – Zentrale Stelle, glts cotech GmbH, IKEM – Institut für Klimaschutz, Energie und Mobilität, INIT GmbH, Leipziger Verkehrbetriebe GmbH, Stadt Leipzig, Technische Universität Dresden
The associated partners Leipziger Messe GmbH and BMW Group Werk Leipzig supported the project from a user perspective.
Consortium leader	Leipziger Verkehrsbetriebe (LVB) GmbH
Budget	Total volume ca. 12 Mio. €
Machen Sie den ersten Schritt – wir kümmern uns um den Rest!
kostenloses Beratungsgespräch vereinbaren
Kontakt

„Haben Sie Fragen oder möchten Sie ein Projekt starten? Wir sind für Sie da! Kontaktieren Sie uns noch heute, um Ihre Ideen zu besprechen, einen Beratungstermin zu vereinbaren oder einfach Hallo zu sagen. Wir freuen uns darauf, von Ihnen zu hören!“

+49 341 602478-90
info@sedenius.com
04159 Leipzig, Bitterfelderstraße 7-9`
    },
    {
      url: "https://sedenius.com/index.php/autonome-transportfahrzeuge-in-der-mikrologistik/",
      date: new Date("2025-06-05T20:38:32"),
      content: `Autonomous Transport Vehicles in Micro-Logistics
MoVMi (Modeling of Urban Traffic Volume as Data Basis for Micro/City-Logistics and Autonomous Transportation)

What role will autonomous transport vehicles play in city logistics? The increasing challenges in parcel delivery, accompanied by rising personnel and energy costs, demand innovative solutions. Autonomous delivery and transport vehicles are considered a promising answer. Although research is already underway on specific solutions, the question remains open as to how many vehicles with what specifications are needed to meet the demand for delivery services in real traffic environments. Similarly unclear is the effective placement of micro-hubs (depots) as delivery bases.
Transparency for Efficient Micro-Logistics

This project has the clear goal of creating a transparent data set to assess the effectiveness of micro-logistics in urban areas. Existing data, survey results, and synthetically generated data are fused through simulation. The logistics simulation utilizes these as input parameters.
Surveys and Simulations for Autonomous Transport Management

To capture logistics demand, a survey is conducted. In parallel, we create a motion model for autonomous transport vehicles through simulations. This model considers transport speed depending on various operational parameters. Based on this, we develop a logistics simulation to estimate the required number and type of transport systems.
Logistics Demand Maps and Autonomous Transport Models

Fundamentally, we aim to create a map of logistics demand in the city center of Leipzig, as well as a data model of autonomous transport systems for speed calculation. Furthermore, a map will be created indicating where autonomous transport vehicles in micro-logistics can be effectively deployed with what parameters. Our findings should not only be applicable locally but also transferable to other areas, thus enabling broader analysis.
Sedenius Focus Areas
Project Management and Literature Review, Risk Management

In this work package, we adopt a comprehensive approach to assess the potential of autonomous delivery systems for urban areas like Leipzig. We conduct detailed market and literature research, take on project leadership and coordination, as well as risk management. Scientific-technical organization, documentation, and project control are our core tasks. Identifying dependencies and synergies between work packages lays the foundation for regular exchanges, optimizing our project implementation.
Simulative Test Environment for automated guided vehicle (AGV) Interaction and Dynamic Environment

Our simulation expertise comes to full fruition in the second work package. We create a test environment where the interaction between driverless transport vehicles (AGV) and their dynamic environment is simulated. This includes, among other things, parametrization movement patterns of traffic participants influencing AGV navigation. From this, a model for average transport speed in dynamic environments is derived. We use this model, in conjunction with the map to conduct simulative investigations and estimations of AGV demand. We analyze various aspects such as Micro Hub locations, route planning approaches, and the number and types of AGV . The results are presented visually as overlays on Open Street Maps (OSM).
Simulation Model for Optimized Parcel Delivery

The result of the fourth work package is a comprehensive simulation model. This enables the analysis of various parcel delivery scenarios and identifies bottlenecks in delivery considering the placement of micro-hubs. We visualize the (maximum) flow of parcel streams in different scenarios, including the placement of micro-hubs and extrapolation of future demand.
Fact Sheet
Association coordinator	Sedenius Engineering GmbH
Bitterfelder Str. 7-9, 04129 Leipzig
FKZ: 19F1148
Volume (at the time of approval)	130.061,72 €, 70 % funding by BMDV
Term (at the time of approval)	05/2023- 10/2024
Project partner	Deutsches Zentrum für Luft- und Raumfahrt e.V. (DLR), Berlin
Westsächsischen Hochschule Zwickau, Zwickau
Machen Sie den ersten Schritt – wir kümmern uns um den Rest!
kostenloses Beratungsgespräch vereinbaren
Kontakt

„Haben Sie Fragen oder möchten Sie ein Projekt starten? Wir sind für Sie da! Kontaktieren Sie uns noch heute, um Ihre Ideen zu besprechen, einen Beratungstermin zu vereinbaren oder einfach Hallo zu sagen. Wir freuen uns darauf, von Ihnen zu hören!“

+49 341 602478-90
info@sedenius.com
04159 Leipzig, Bitterfelderstraße 7-9`
    },
    {
      url: "https://sedenius.com/index.php/adam-automous-air-navigation-with-3d-maps/",
      date: new Date("2025-06-05T20:38:32"),
      content: `ADAM Automous Air Navigation with 3D Maps
ADAM (Advanced Airspace Mapping) – Autonomous Air Navigation with 3D Maps

The ADAM project develops innovative 3D Maps that will enhance the safety and planning of drones and autonomous aircraft in lower airspace. These maps are intended to be available as a useful service in the aviation sector in the future. Furthermore, they can be used for establishing digital test fields and virtual environments for testing purposes.
Innovations for Autonomous Flight Navigation

With the increasing popularity of air taxis and delivery drones, the requirements for safe and autonomous flight navigation are growing. Particularly at low altitudes, drones need to detect obstacles to fly safely. While cars already use digital maps for autonomous driving, such maps are lacking for drone navigation. The ADAM project aims to fill this gap.
Mapping with Drones for 3D Maps

ADAM utilizes drones for mapping to create specialized maps. These maps contain crucial information and are created using artificial intelligence. They help drones fly safely at low altitudes and ensure timely detection of obstacles. These maps are expected to be integrated into air traffic control technology in the future, thus enhancing safety.
How about the implementation?

The existing virtual and real test field will be expanded to accommodate the development of an advanced drone. This drone will be equipped with special sensors that enable it to accurately detect obstacles. Additionally, digital mapping of lower airspace will be conducted in the test environment to gather precise data. This data serves as a reference for the aforementioned maps developed as part of the project. A particular focus is on the development of intelligent algorithms capable of automatically annotating the 3D Maps. This turns the maps into an important basis for planning optimal flight routes. Georeferenced 3D Maps containing vital information will also be created within the project, which can be integrated into air traffic technology. At the conclusion of the project, a demonstration of autonomous flights based on the developed highly accurate 3D Maps is planned.
Positive Impacts of 3D Maps on Autonomous Flight Navigation

The use of these maps will make drone operations safer and facilitate the approval of autonomous aircraft. This means fewer expensive sensors are needed on drones, allowing for a greater focus on detecting other aircraft. The ADAM project will contribute to making airspace safer and enabling new services for aviation. It also supports the federal initiative to establish a German urban air traffic market.
Sedenius Focus Areas

The development of AI-based trajectory planning on 3D Maps involves several crucial steps. This includes calculating a collision-free target trajectory while considering static and dynamic objects in the target corridor. Following this calculation, a redundant collision check and evaluation of the target maneuvers are conducted, with subsequent feedback to the control center.

Another focus is on the design and implementation of the graphical interface of the control center. The environmental model is successfully transferred to the control center, with the control center’s UI providing a visual representation. The control center monitors the timeliness of the environmental model, the drone’s trajectory interface, and navigation-relevant system states. Additionally, the control center offers an interactive environmental model with a user interface to control the drone in the (virtual) test field.

Manual trajectory configuration, trajectory transmission, and trajectory execution are carried out through the desired state specification, in the form of a pose including derivatives. The trajectory interface enables drone control considering latencies in the transmission path.

An important integration is the incorporation of the control center into the simulation environment to test the developed components. This includes virtualization of a sample route for the simulative development of planners and controllers in a closed simulation environment.

Validation of collision avoidance algorithms is performed using the overall simulation. Additionally, online transmission is successfully integrated into the established control center. This comprehensive process ensures efficient development and precise validation of AI-based trajectory planning on 3D Maps.
Fact Sheet
Association coordinator	Fraunhofer-Institut für Verkehrs- und Infrastruktursysteme IVI
Volume (at the time of approval)	4.431.693,29 Euro (65,24 % funding by BMDV)
Term (at the time of approval)	09/2023 – 08/2026
Project partner	Continental Automotive Technologies GmbH, Frankfurt am Main , Autonom Elektrisch Fliegen gGmbH, Kamenz , Airclip Service GmbH & Co KG Dresden, Droniq GmbH, Frankfurt am Main, BIT Technology Solutions GmbH, München, PKTEC Pauli & Kayser Ingenieurgesellschaft mbH, Schutterwald, Technische Universität München, München, Fraunhofer-Institut für Optronik, Systemtechnik und Bildauswertung IOSB
Machen Sie den ersten Schritt – wir kümmern uns um den Rest!
kostenloses Beratungsgespräch vereinbaren
Kontakt

„Haben Sie Fragen oder möchten Sie ein Projekt starten? Wir sind für Sie da! Kontaktieren Sie uns noch heute, um Ihre Ideen zu besprechen, einen Beratungstermin zu vereinbaren oder einfach Hallo zu sagen. Wir freuen uns darauf, von Ihnen zu hören!“

+49 341 602478-90
info@sedenius.com
04159 Leipzig, Bitterfelderstraße 7-9` 
    }
   ]
});

//Insert into CompanyDBModel - valid (Sedenius Engineering GmbH example)
db.CompanyDBModel.insertOne({
  _id: "6e4434d0-4204-4a8b-a057-1184d3b4d65a",
  tax_no: "DE284267948",
  urls:{
      main: "https://sedenius.com/",
      career: "https://sedenius.com/index.php/karriere/",
      news: "https://example.com/"
    },
  logo: "https://sedenius.com/wp-content/uploads/2025/01/Sednius_Black_Bg@4x.png",
  name: "Sedenius Engineering GmbH",
  tags: [
    "Mobile Robotik",
    "Sensordatenverarbeitung",
    "Sedenius Model Car",
    "Dashboards",
    "Mobile Robotik",
    "IoT & eingebettete Systeme"
  ],
  description_long: "Die Sedenius Engineering GmbH mit Sitz in Leipzig ist ein innovatives Technologieunternehmen, das sich auf intelligente Systemintegration und datengetriebene Lösungen in den Bereichen Mobilität, Logistik und Industrie spezialisiert hat. Seit der Gründung im Jahr 2012 in Ingolstadt verfolgt Sedenius das Ziel, die Entwicklung autonomer Fahr- und Transportsysteme maßgeblich mitzugestalten. Heute agiert das Unternehmen als kompetenter Partner für Hersteller, Zulieferer und Dienstleister in der Automobil- und Logistikbranche sowie im öffentlichen Verkehrswesen.",
  description_short: "Seit 2012 gestaltet Sedenius Engineering GmbH innovative Lösungen für Mobilität, Logistik und Industrie. Mit einem erfahrenen Team aus Ingenieuren und Softwareentwicklern setzet Sedenius Engineering GmbH Projekte um, die technische Exzellenz mit praktischen Lösungen verbinden.",
  use_cases: [
    {
      title: "Dashboards",
      description: "Daten im Blick behalten, Entscheidungen optimieren. In einer Welt voller Daten ist der richtige Überblick entscheidend. Mit Sedenius Engineering GmbHs individuell entwickelten Dashboards behalten Sie jederzeit die Kontrolle über Ihre wichtigsten Kennzahlen. Sedenius Engineering GmbH hilft Ihnen, komplexe Daten verständlich und übersichtlich darzustellen, in Echtzeit, interaktiv und exakt auf Ihre Anforderungen zugeschnitten.",
      references: []
    }
  ],
  references: [],
  contact: {
    contact_partner: "Andreas Amann Dipl.-Inf.(FH) & Marcel Graef (M.Sc.)",
    street: "Bitterfelderstraße",
    no: "7-9",
    zip: "04129",
    city: "Leipzig",
    phone: "+4934160247890",
    email: "info@sedenius.com",
    coordinates: {
                "lat": 51.3577,
                "lon": 12.3902
    }
  },
  last_update: new Date("2025-07-17T13:03:32"),
  key_facts: [
    "Mobile Robotik",
    "Sensordatenverarbeitung",
    "Sedenius Model Car",
    "Dashboards",
    "Mobile Robotik",
    "IoT & eingebettete Systeme",
    "Sensordatenverarbeitung für autonome Fahrzeuge"
  ]
});

//Insert into CompanyOverviewDBModel - valid (Sedenius Engineering GmbH example)
db.CompanyOverviewDBModel.insertOne({
  _id: "6e4434d0-4204-4a8b-a057-1184d3b4d65a",
  logo: "https://sedenius.com/wp-content/uploads/2025/01/Sednius_Black_Bg@4x.png",
  name: "Sedenius Engineering GmbH",
  description: "Seit 2012 gestaltet Sedenius Engineering GmbH innovative Lösungen für Mobilität, Logistik und Industrie. Mit einem erfahrenen Team aus Ingenieuren und Softwareentwicklern setzet Sedenius Engineering GmbH Projekte um, die technische Exzellenz mit praktischen Lösungen verbinden.",
  location: {
    street: "Bitterfelderstraße",
    no: "7-9",
    zip: "04129",
    city: "Leipzig",
    coordinates: {
                "lat": 51.3577,
                "lon": 12.3899
    }
  },
  tags: [
    "Mobile Robotik",
    "Sensordatenverarbeitung",
    "Sedenius Model Car",
    "Dashboards",
    "Mobile Robotik",
    "IoT & eingebettete Systeme"
  ]
});