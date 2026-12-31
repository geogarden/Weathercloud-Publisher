# Weathercloud Publisher

![Weathercloud Publisher](custom_components/weathercloud_publisher/brand/icon.png)

Integracja społecznościowa Home Assistant wysyła lokalne pomiary do [Weathercloud](https://weathercloud.net/en/api) przez HTTPS. Działa z encjami sensor, w tym z odbiornikami rtl_433. Interfejs po polsku i angielsku.

## Instalacja i aktualizacja

1. W Marketplace (HACS) otwórz menu ⋮ i dodaj https://github.com/geogarden/Weathercloud-Publishe jako repozytorium niestandardowe typu Integracja. Pobierz Weathercloud Publisher. Alternatywnie wypakuj katalog custom_components z paczki wydania do /config.
2. Uruchom ponownie Home Assistant. Przy aktualizacji z 1.0.1 pozostaw istniejący wpis integracji.
3. Przy pierwszej instalacji wybierz Ustawienia → Urządzenia i usługi → Dodaj integrację → Weathercloud Publisher.
4. W Weathercloud otwórz ustawienia urządzenia i wybierz połączenie urządzenia. WID i KEY wpisz lokalnie w HA. Nie publikuj klucza ani kopii konfiguracji.
5. Wybierz temperaturę zewnętrzną (°C) i wilgotność (%). Po zapisaniu rozpoczyna się wysyłka. Zmiany wprowadzisz przez menu ⋮ wpisu → Skonfiguruj ponownie. Puste pole KEY zachowuje obecny klucz.

## Pomiary

Punkt rosy jest obliczany z temperatury i wilgotności, jeśli wynik mieści się w zakresie API. Opcjonalne Last seen wymaga daty ISO ze strefą czasową. Brak sygnału przez ponad 15 minut lub błąd pomiaru podstawowego wstrzymuje wysyłkę. Bez Last seen integracja nie wykrywa zamrożonego odczytu.

Opcjonalnie wybierz temperaturę i wilgotność wewnętrzną (°C, %), ciśnienie (hPa), prędkość wiatru (m/s), kierunek (°) i sumę opadu od północy (mm). Nieprawidłowe pola opcjonalne są pomijane i widoczne w atrybucie skipped. Link HTTPS do strony stacji można podać ręcznie, aby otwierać ją z urządzenia w HA.

## Diagnostyka

Automat sprawdza termin co 15 sekund. Odstęp między próbami wynosi co najmniej 605 sekund, także dla przycisku „Wyślij teraz”. Liczniki dotyczą prób sieciowych i są przechowywane po restarcie. Odpowiedź 401 oznacza problem z WID lub KEY, 429 oznacza przekroczony limit. Sprawdź, czy inna aplikacja nie wysyła do tej samej stacji.

Stan techniczny sensora po sukcesie to teraz `sent` (wyświetlany jako „Wysłano”). Zaktualizuj ewentualne automatyzacje korzystające z poprzedniego tekstu. Atrybuty pomiarów zawierają wartości przeskalowane zgodnie z API.
