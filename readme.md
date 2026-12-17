# Završni projekat: Market Plus, mart 2024.

Market Plus je lanac od deset prodavnica u pet gradova, plus online prodavnica. Svakog dana stižu tri fajla: sve što je tog dana prodato, novi i izmenjeni kupci tog dana i novi proizvodi tog dana.

## Ukratko: šta radite

Pravite tok podataka za Market Plus, od sirovih CSV fajlova do dimenzionalnog modela. Tok je **inkrementalan**: svako pokretanje obradi samo jedan, sledeći dan. Pakujete ga u job koji se sam pokreće po rasporedu, dok ne obradi svih šest dana. Na kraju ubrzavate kolegin spori Spark kod.

| #   | Šta radite                                                                 | Šta predajete            |
| --- | -------------------------------------------------------------------------- | ------------------------ |
| 1   | Pravite šeme i volume i uploadujete sve podatke                            | —                        |
| 2   | **Učitavanje**: svako pokretanje u raw tabele dodaje fajlove sledećeg dana | `01_raw.py`              |
| 3   | **Čišćenje**: `MERGE` novog dana u čiste tabele, **UDF** za telefone       | 3 notebooka              |
| 4   | **Model**: dimenzionalni model za prodaju                                  | `03_model.py`            |
| 5   | **Održavanje**: zaseban notebook koji održava tabele                       | `04_odrzavanje.py`       |
| 6   | **Job**: notebooci kao taskovi, po rasporedu, email kad padne              | `job.yml`, `job_run.png` |
| 7   | **Spori kod**: kolegin Spark kod prepravljate tako da radi isto, ali brže  | `brzi_kod.py`            |

Sve zajedno je posao za tri do četiri sata.

Sve predajete kao jedan zip na Slacku (deo [Predaja](#predaja)). **Rok je ponedeljak, 21. decembar, u 10:00.**

Predavač vaš kod neće pokretati. Ocenjuje ono što predate: kod, screenshot, izvoz joba i brojeve u `odgovori.md`.

Radite redom. Posle većine zadataka imate **proveru**, odnosno broj koji treba da dobijete. Ako se poklapa, na dobrom ste putu.

---

## Podaci

Dobili ste zip na Slacku. Kad ga raspakujete, dobićete:

```
projekat/
  README.md         ovo uputstvo
  spori_kod.py      kolegin kod za zadatak 7
  podaci/
    prodaja/        prodaja_2024-03-01.csv ... prodaja_2024-03-06.csv
    kupci/          kupci_2024-03-01.csv ... kupci_2024-03-06.csv
    proizvodi/      proizvodi_2024-03-01.csv ... proizvodi_2024-03-06.csv
```

Za svaki od šest dana (1. do 6. mart) postoje tri fajla. **Svaki fajl ima samo podatke svog dana**: nema zakasnelih redova iz ranijih dana. Svi su obični CSV-ovi sa zaglavljem.

**`prodaja/prodaja_2024-03-DD.csv`**: sve što je tog dana prodato. Jedan red je jedan proizvod na računu, pa račun sa četiri proizvoda zauzima četiri reda.

```
order_id,created_at,customer_id,store,product_id,qty,unit_price
R-100665,2024-03-01 21:13:57,3452,Market Plus Novi Beograd,12,4,196.71
R-100665,2024-03-01 21:13:57,3452,Market Plus Novi Beograd,49,3,774.67
```

`customer_id` je prazan kad kupac nema karticu lojalnosti. `store` je ime prodavnice.

**`kupci/kupci_2024-03-DD.csv`**: `customer_id, name, email, phone, city`. Prvog dana stiže ceo spisak kupaca. Posle toga stižu samo kupci koji su se tog dana **registrovali** i kupci kojima su se tog dana **promenili podaci** (telefon, email ili grad). Izmenjen kupac dolazi ceo, sa novim vrednostima. Kupci kojih nema u fajlu se nisu promenili i ostaju kakvi su bili.

**`proizvodi/proizvodi_2024-03-DD.csv`**: `product_id, name, category, price`. Prvog dana stiže ceo spisak proizvoda, a svakog sledećeg dana jedan nov proizvod.

### Šta nije u redu sa podacima

Podaci su uglavnom čisti, ali tri stvari morate da rešite:

1. Neki računi su u fajlu dva puta. Oba primerka su potpuno ista.
2. Telefoni su zapisani na pet različitih načina (`0641234567`, `064 123 4567`, `+381 64 1234567`...), a neki uopšte nisu pravi brojevi.
3. U prodaji se pojavljuje proizvod koji nikad ne stigne na spisak proizvoda.

---

## Zadaci

Sve pravite u katalogu `workspace`: šeme `projekat_raw`, `projekat_refined` i `projekat_modeled` i volume `workspace.projekat_raw.fajlovi`.

### Kako radi obrada dan po dan

U pravoj firmi svake noći stigne nov fajl. Job obradi samo njega i doda ga na ono što je već obrađeno, ne čita sve ispočetka. To ćemo da odglumimo: svih šest dana je u volume-u od početka, ali job pri svakom pokretanju uzme samo jedan, sledeći dan.

Jedno pokretanje joba izgleda ovako:

1. `01_raw` pogleda koji dani su već u raw tabelama, uzme prvi dan koji fali i doda ga.
2. `02_refined_prodaja`, `02_refined_kupci` i `02_refined_proizvodi` iz raw tabela uzmu samo taj dan i `MERGE`-uju ga u čiste tabele.
3. `03_model` napravi tabele modela ispočetka, od svega što je do tada obrađeno.
4. `04_odrzavanje` održava tabele.

Posle prvog pokretanja u tabelama je 1. mart, posle drugog 1. i 2. mart, i tako do šestog. Sedmo pokretanje nema nov dan: `01_raw` ispiše da nema novih podataka, a ostali notebooci još jednom obrade 6. mart. `MERGE` tada ispiše da je redove ažurirao, ali vrednosti su iste, pa se podaci ne menjaju.

Zato svaki notebook iz zadataka 2 do 5 mora:

- da radi sam, od prve do poslednje ćelije, kad ga pokrene job. Bez ćelija koje se pokreću ručno, bez ručnog menjanja putanja ili datuma i bez parametara;
- sam da pronađe šta treba da obradi: `01_raw` prvi dan koji još nije učitan, a refined notebooci poslednji dan koji je `01_raw` učitao;
- da ne napravi duplikate kad isti dan obradi ponovo.

**Kako da testirate dok pišete:** pokrenite ručno, redom, `01_raw`, pa sva tri `02_refined` notebooka, pa `03_model`, pa `04_odrzavanje`, i uporedite brojeve sa proverama posle prvog dana. Pazite: svako novo pokretanje `01_raw` učita sledeći dan. Ako hoćete da krenete ispočetka, obrišite sve tabele u tri šeme i krenite opet od `01_raw`.

### Brzina

Upiti nad vašim tabelama treba da budu brzi. Koristite odgovarajuće tehnike clusteringa.

### 1. Priprema

Napravite tri šeme i volume. Uploadujte sadržaj foldera `podaci` u volume tako da dobijete ovaj raspored:

```
/Volumes/workspace/projekat_raw/fajlovi/prodaja/prodaja_2024-03-01.csv
...
/Volumes/workspace/projekat_raw/fajlovi/prodaja/prodaja_2024-03-06.csv
/Volumes/workspace/projekat_raw/fajlovi/kupci/kupci_2024-03-01.csv
...
/Volumes/workspace/projekat_raw/fajlovi/proizvodi/proizvodi_2024-03-06.csv
```

Uploadujte svih 18 fajlova odjednom. Ništa više ne uploadujete do kraja projekta.

### 2. Raw

U notebooku `01_raw` pronađite sledeći dan koji još nije učitan i njegova tri fajla **dodajte** (`append`) u tri tabele u šemi `projekat_raw`: `prodaja`, `kupci` i `proizvodi`. Tačno onako kako su stigli, bez ikakvog čišćenja. Svakoj tabeli dodajte kolonu `izvorni_fajl` sa imenom fajla iz kog je red došao. Ispišite koji ste dan učitali.

Koji je dan sledeći, notebook zaključuje iz onoga što je već u raw tabelama. Ako za sledeći dan nema fajla, ispišite da nema novih podataka i ne radite ništa više.

**Provera posle prvog dana:** `prodaja` 3571, `kupci` 5030, `proizvodi` 60.

### 3. Refined

Napravite tri notebooka, `02_refined_prodaja`, `02_refined_kupci` i `02_refined_proizvodi`. Svaki puni čistu tabelu u šemi `projekat_refined`, sa pravim tipovima i ovim kolonama:

| Tabela      | Kolone                                                                                                                                              |
| ----------- | --------------------------------------------------------------------------------------------------------------------------------------------------- |
| `prodaja`   | `racun_id`, `vreme`, `datum`, `customer_id`, `prodavnica`, `product_id`, `kolicina`, `cena`, `iznos` (količina puta cena, zaokruženo na 2 decimale) |
| `kupci`     | `customer_id`, `ime`, `email`, `telefon`, `grad`                                                                                                    |
| `proizvodi` | `product_id`, `naziv`, `kategorija`, `cena`                                                                                                         |

Sva tri notebooka rade isto:

1. Iz raw tabele uzmu samo redove poslednjeg učitanog dana.
2. Očiste ih i `MERGE`-uju u refined tabelu po pravom ključu. Koji je ključ, odredite sami. Ispišu koliko je redova ubačeno, a koliko ažurirano.

U tabeli `prodaja` ne sme biti duplikata. U tabeli `kupci` se novi kupci dodaju, izmenjeni se ažuriraju, a svi ostali ostaju.

Telefon mora biti zapisan kao `+381641234567`, a ako broj nije pravi, ostaje prazan (`null`). Za to napišite svoj UDF. Pomoć: biblioteka `phonenumbers`.

**Provera posle prvog dana:** `prodaja` 3538, `kupci` 5030, `proizvodi` 60. **Posle drugog dana** `MERGE` kupaca ispiše: ubačeno 30, ažurirano 40.

### 4. Model

U notebooku `03_model` dizajnirajte dimenzionalni model za prodaju, u šemi `projekat_modeled`. Iz modela treba lako da se odgovori na pitanja: koliko se prodalo, čega, kome, u kojoj prodavnici i kog dana. Tabele modela svako pokretanje pravi iznova, iz svega što je do tada obrađeno.

### 5. Održavanje

Napravite zaseban notebook `04_odrzavanje` koji održava tabele. On je poslednji task u jobu.

### 6. Job

Napravite job `market_plus_projekat`: svaki notebook iz zadataka 2 do 5 je jedan task, sa zavisnostima između njih. Kad job padne, treba da vam stigne email. Obrišite sve tabele iz tri šeme, podesite raspored na svakih par minuta i pustite job da obradi svih šest dana. Kad završi, pauzirajte raspored.

Predajete:

- `job_run.png`: screenshot spiska pokretanja (vidi se više uspešnih) i grafa taskova.
- `job.yml`: na stranici joba **⋮** gore desno, **View as code**, **YAML**, **Copy**.

**Provera posle šestog dana (i posle svakog sledećeg pokretanja, isto):** `raw.prodaja` 22948, `raw.kupci` 5380, `raw.proizvodi` 65, `refined.prodaja` 22735, `refined.kupci` 5180, `refined.proizvodi` 65.

### 7. Spori kod

U zipu ste dobili i `spori_kod.py`. Kolega je u njemu odgovorio na pet poslovnih pitanja (A do E), čitajući iz `refined.prodaja` i `raw.proizvodi`. Rezultati su tačni, ali kod radi sporo. Uploadujte ga i pokrenite kad job obradi svih šest dana.

**Akcija** je naredba koja pokreće stvarno izvršavanje: `count()`, `collect()`, `first()`, `display()`, `show()` i upis u tabelu. Ako je akcija u petlji, računa se onoliko puta koliko se petlja izvrši.

Za svaki deo (A do E):

1. Zapišite šta kod ispiše (to se traži u `odgovori.md`).
2. Prebrojte koliko akcija izvrši spori kod.
3. Napišite brži kod koji daje isti rezultat. U `brzi_kod.py` napravite pet ćelija, od A do E.
4. Prebrojte koliko akcija izvrši vaš kod.
5. U jednoj ili dve rečenice objasnite šta je bilo sporo i šta ste promenili.

---

## Predaja

### Šta predajete

Jedan zip sa imenom `projekat_ime_prezime.zip` (na primer `projekat_ana_petrovic.zip`). U njemu je folder sa ovim fajlovima:

```
projekat_ana_petrovic/
  01_raw.py                 zadatak 2
  02_refined_prodaja.py     zadatak 3
  02_refined_kupci.py       zadatak 3
  02_refined_proizvodi.py   zadatak 3
  03_model.py               zadatak 4
  04_odrzavanje.py          zadatak 5
  job.yml                   zadatak 6
  job_run.png               zadatak 6
  brzi_kod.py               zadatak 7
  odgovori.md               brojevi i odgovori iz svih zadataka
```

Notebook izvozite ovako: otvorite ga, pa **File → Export → Source file**. Dobićete `.py` fajl. Ako treba, preimenujte ga da se zove kao u spisku.

Ako neki fajl fali ili se drugačije zove, gubite poene samo za taj fajl, ne za ceo zadatak. Svejedno proverite spisak pre slanja.

### `odgovori.md`

Kopirajte ovaj šablon i upišite vrednosti posle dvotačke. Ne menjajte redove ni njihov redosled, jer predavač poredi vaše brojeve sa tačnim.

```
# Odgovori: Ime Prezime

## Posle prvog dana
raw.prodaja:
raw.kupci:
raw.proizvodi:
refined.prodaja:
refined.kupci:
refined.proizvodi:

## Drugi dan
MERGE kupaca, ubačeno:
MERGE kupaca, ažurirano:

## Posle svih pokretanja joba
raw.prodaja:
raw.kupci:
raw.proizvodi:
refined.prodaja:
refined.kupci:
refined.proizvodi:
refined.kupci sa telefon = null:
tabele modela, ime i broj redova, svaka u svom redu ispod ovog:

## Zadatak 7
A. prodavnica sa najvećim prihodom i iznos:
A. broj akcija u sporom kodu:
A. broj akcija u vašem kodu:
A. šta je bilo sporo i šta ste promenili:
B. broj računa preko 10.000:
B. broj akcija u sporom kodu:
B. broj akcija u vašem kodu:
B. šta je bilo sporo i šta ste promenili:
C. kategorija sa najvećim prihodom, iznos i udeo:
C. broj akcija u sporom kodu:
C. broj akcija u vašem kodu:
C. šta je bilo sporo i šta ste promenili:
D. najprodavaniji proizvod i broj komada za svaki dan, svaki dan u svom redu ispod ovog:
D. broj akcija u sporom kodu:
D. broj akcija u vašem kodu:
D. šta je bilo sporo i šta ste promenili:
E. prosečan račun sa karticom:
E. prosečan račun bez kartice:
E. prodavnica i tip kupca sa najvećim prosečnim računom, i iznos:
E. broj akcija u sporom kodu:
E. broj akcija u vašem kodu:
E. šta je bilo sporo i šta ste promenili:
```

### Kako predajete

Zip pošaljite predavaču u DM na Slacku najkasnije u ponedeljak, 21. decembra, u 10:00. Pre slanja ga raspakujte na drugo mesto i proverite da su unutra svih 10 fajlova iz spiska.
