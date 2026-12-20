# Odgovori: Sara Gavran
## Posle prvog dana
raw.prodaja: 3571
raw.kupci: 5030
raw.proizvodi: 60
refined.prodaja: 3538
refined.kupci: 5030
refined.proizvodi: 60
## Drugi dan
MERGE kupaca, ubačeno: 30
MERGE kupaca, ažurirano: 40
## Posle svih pokretanja joba
raw.prodaja: 22948
raw.kupci: 5380
raw.proizvodi: 65
refined.prodaja: 22735
refined.kupci: 5180
refined.proizvodi: 65
refined.kupci sa telefon = null: 109
tabele modela, ime i broj redova, svaka u svom redu ispod ovog:
dim_kalendar : 6
dim_kupci : 5180
dim_prodavnica : 11
dim_proizvodi : 65
fact_prodaja : 22735
## Zadatak 7
A. prodavnica sa najvećim prihodom i iznos: Market Plus Online, 4410648.94
A. broj akcija u sporom kodu: 12
A. broj akcija u vašem kodu: 1
A. šta je bilo sporo i šta ste promenili: Spori kod je za svaku prodavnicu izvrsavao collect() i agregaciju unutar petlje, dok sam ja koristila groupBy() i agg() za obracun svih prodavnica odjednom.
B. broj računa preko 10.000: 340
B. broj akcija u sporom kodu: 1
B. broj akcija u vašem kodu: 1
B. šta je bilo sporo i šta ste promenili: Spori kod je pomocu collect() prebacivao sve podatke na driver i agregirao kroz petlju, dok sam ja koristila spark fje za agregaciju, filtriranje i brojanje.
C. kategorija sa najvećim prihodom, iznos i udeo: kozmetika, 4588879.35, 15.53%
C. broj akcija u sporom kodu: 3
C. broj akcija u vašem kodu: 1
C. šta je bilo sporo i šta ste promenili: Uklonila sam nepotrebni count() i zasebno racunanje pomocu collect(); koristila sam window fju za izracunavanje udela u ukupnim prihodima
D. najprodavaniji proizvod i broj komada za svaki dan, svaki dan u svom redu ispod ovog:
2024-03-01	Maramice 100 kom	246
2024-03-02	Maramice 100 kom	305
2024-03-03	Pršuta 100g	        281
2024-03-04	Paprika 1kg	        208
2024-03-05	Četkica za zube	    218
2024-03-06	Kroasan	            199
D. broj akcija u sporom kodu: 13
D. broj akcija u vašem kodu: 1
D. šta je bilo sporo i šta ste promenili: Spori kod pronalazi za svaki datum pojedinacno najprodavaniji proizvod i vrsi dve akcije unutar petlje; ja sam koristila grupnu agregaciju, window fju i join za istovremenu obradu svih datuma odjednom
E. prosečan račun sa karticom: 4526.82
E. prosečan račun bez kartice: 4560.30
E. prodavnica i tip kupca sa najvećim prosečnim računom, i iznos: Market Plus Medijana, bez kartice, 5413.90
E. broj akcija u sporom kodu: 6
E. broj akcija u vašem kodu: 2
E. šta je bilo sporo i šta ste promenili: Spori kod koristi Python UDF fju koja dosta usporava izvrsavanje, i vise puta izvrsava akciju unutar petlje; ja sam UDF zamenila sa when(), a proseke sam racunala grupnim agregacijama
