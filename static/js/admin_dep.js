document.addEventListener('DOMContentLoaded', function() {
    
    // --- 1. BEZPIECZNE POBRANIE JQUERY ---
    // Sprawdzamy, czy jQuery jest w 'django.jQuery' (standard) czy 'window.jQuery' (Jazzmin/Global)
    var $ = window.jQuery || (window.django ? window.django.jQuery : null);

    if (!$) {
        console.error("BŁĄD KRYTYCZNY: Nie znaleziono biblioteki jQuery!");
        return;
    }

    console.log("Skrypt admin_dep.js załadowany. Używam jQuery w wersji: " + $.fn.jquery);

    // --- 2. GŁÓWNA FUNKCJA LOGIKI ---
    function initDynamicDropdowns() {
        var $make = $('#id_make');
        var $model = $('#id_model');
        var url = '/ajax/load-models/';

        // Jeśli nie ma pól (nie jesteśmy w edycji), przerywamy
        if ($make.length === 0 || $model.length === 0) {
            return;
        }

        console.log("Znaleziono pola Marka i Model. Inicjalizacja...");

        // Funkcja blokująca/odblokowująca
        function toggleModelState() {
            var makeId = $make.val();

            if (!makeId) {
                // ZABLOKUJ
                $model.prop('disabled', true);
                $model.empty();
                $model.append('<option value="">Najpierw wybierz markę</option>');
                
                // Reset Select2 (jeśli Jazzmin go używa)
                if ($model.hasClass("select2-hidden-accessible")) {
                    $model.val(null).trigger('change');
                }
            } else {
                // ODBLOKUJ
                $model.prop('disabled', false);
            }
        }

        // Obsługa zmiany Marki
        $make.on('change', function() {
            var makeId = $(this).val();
            console.log("Zmiana marki na ID: " + makeId);

            // Blokujemy wizualnie na czas ładowania
            $model.empty();
            $model.append('<option value="">Ładowanie...</option>');
            $model.prop('disabled', true);
            
            // Odświeżamy Select2 żeby pokazał "Ładowanie..."
            if ($model.hasClass("select2-hidden-accessible")) {
                $model.trigger('change');
            }

            if (makeId) {
                $.ajax({
                    url: url,
                    data: { 'make': makeId },
                    success: function(data) {
                        $model.html(data);
                        $model.prop('disabled', false);
                        
                        // Bardzo ważne: Informujemy Jazzmin/Select2 o nowych danych
                        if ($model.hasClass("select2-hidden-accessible")) {
                            $model.trigger('change');
                        }
                        console.log("Modele załadowane pomyślnie.");
                    },
                    error: function() {
                        $model.html('<option value="">Błąd pobierania</option>');
                    }
                });
            } else {
                toggleModelState();
            }
        });

        // Stan początkowy (przy wejściu na stronę)
        if (!$make.val()) {
            toggleModelState();
        }
    }

    // --- 3. OPÓŹNIENIE DLA JAZZMINA ---
    // Jazzmin inicjalizuje swoje widgety po załadowaniu strony.
    // My czekamy 300ms, żeby nadpisać jego ustawienia.
    setTimeout(initDynamicDropdowns, 300);
});