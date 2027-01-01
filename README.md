# Road Racer – wycinki OSM

Katalog catalog.json zawiera sześć prostokątnych wycinków miejskich (regions) i trzy korytarze (corridors). Granice coverage są w kolejności zachód, południe, wschód, północ. Dane © OpenStreetMap contributors, Geofabrik, ODbL 1.0. Każdy katalog ma LICENSE.txt. Nie jest to pełne pokrycie regionu.

Wersja osm-20261230-v1 pozostaje bez zmian. Aby odtworzyć prostokąty Elbląga i Giżycka, uruchom w repozytorium python3 build-cities.py /ścieżka/warminsko-mazurskie-261231.osm.pbf (Python 3.12, osmium 4.4.0). Import obejmuje odcinki ulic i budynki. Nie pobiera dodatkowych punktów znaków. Korytarze są generowane w repo gry według games/road-racer/motorway/README.md.
Po zmianach przelicz bytes i sha256 dla korytarzy oraz skopiuj catalog.json do offline-regions.json w obu wersjach gry i odtwórz ich manifesty aplikacji. Bez PBF w repozytorium. Serwuj na tym samym origin pod /road-racer-maps/.

Rozszerzona paczka zachowuje odcinki, węzły i reguły skrętu poprzedniej wersji. Nowe opcjonalne pola zawierają tagi OSM pasów, poboczy i celów oraz uproszczone krawędzie lasów i szpalerów w woods (kolejno długość, szerokość geograficzna w jednostkach 0,00001°). previousSha256 pozwala sprawdzić lokalny plik poprzedniej wersji. Odśwież pobiera aktualne dane. Źródła nadal w LICENSE.txt przy paczkach. Brak pomiarów DEM.
