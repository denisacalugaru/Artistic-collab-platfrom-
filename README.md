Artistic Collab - Platforma Marketplace pentru Artisti
Artistic Collab este o aplicatie web dezvoltata in Python folosind framework-ul Flask, destinata artistilor care doresc sa-si expuna lucrarile si cumparatorilor interesati de achizitii de arta.

Functionalitati Principale
1. Gestiune Utilizatori si Roluri
Sistem de autentificare: Inregistrare si logare securizata folosind hashing pentru parole.

Roluri Diferentiate:

Artist: Poate incarca, gestiona si sterge propriile creatii.

Buyer (Cumparator): Poate naviga prin galerii, adauga produse in cos si finaliza comenzi.

Profil Public: Fiecare artist are o pagina dedicata unde isi expune portofoliul de lucrari.

2. Marketplace si Galerie
Feed principal: Afiseaza cele mai recente lucrari adaugate pe platforma.

Detalii Produs: Vizualizarea descrierii complete, a pretului si a autorului.

Cautare: Sistem de filtrare a lucrarilor dupa titlu, descriere sau numele artistului.

3. Cos de Cumparaturi si Mesagerie
Sistem de cos: Gestionare produse bazata pe sesiuni (disponibil pentru cumparatori).

Mesagerie: Sistem de comunicare directa intre utilizatori cu istoric salvat in baza de date.

Tehnologii Utilizate
Backend: Python 3, Flask

Baza de date: PostgreSQL (via Flask-SQLAlchemy)

Autentificare: Flask-Session, Werkzeug

Identificatori: UUID pentru securizarea ID-urilor in URL-uri

Structura Bazei de Date
User: Stocheaza informatiile despre utilizatori, parolele hash-uite si rolurile.

Artwork: Contine detaliile despre lucrarile de arta, pretul si legatura cu artistul.

Message: Gestioneaza interactiunile dintre utilizatori (expeditor, destinatar, continut).
