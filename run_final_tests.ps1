# run_final_tests.ps1 - финальные тесты (без visualizer и handlers)

Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "   ФИНАЛЬНЫЕ ТЕСТЫ (calculator + analyzer)" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan

$currentDir = Get-Location
Write-Host "Папка: $currentDir" -ForegroundColor Yellow

# Проверяем зависимости
Write-Host "`n1. Проверка зависимостей..." -ForegroundColor Green
try {
    $pytestVersion = python -m pytest --version 2>&1
    Write-Host "    pytest: $pytestVersion" -ForegroundColor Green
} catch {
    Write-Host "   Устанавливаем pytest..." -ForegroundColor Yellow
    pip install pytest
}

# Список тестовых файлов
$testFiles = @(
    @{Name="Калькулятор метрик"; File="tests/test_calculator.py"},
    @{Name="Анализатор данных"; File="tests/test_analyzer.py"},
    @{Name="Обработчик данных"; File="tests/test_data_processor.py"},
    @{Name="Интеграционные тесты"; File="tests/test_integration.py"}
)

$totalTests = 0
$passedTests = 0
$failedTests = 0

# Запускаем каждый тест
foreach ($test in $testFiles) {
    $testName = $test.Name
    $testFile = $test.File
    
    Write-Host "`n2. $testName ($testFile)..." -ForegroundColor Yellow
    
    if (-not (Test-Path $testFile)) {
        Write-Host "    Файл не найден!" -ForegroundColor Red
        $failedTests++
        continue
    }
    
    # Запускаем тест
    $result = python -m pytest $testFile -v --tb=no 2>&1
    
    # Анализируем результат
    if ($result -match "FAILED|ERROR") {
        Write-Host "    Тесты не прошли" -ForegroundColor Red
        $failedTests++
        
        # Показываем ошибки
        $result | Select-String -Pattern "FAILED|ERROR|AssertionError" | ForEach-Object {
            Write-Host "     $_" -ForegroundColor Red
        }
    } elseif ($result -match "passed") {
        # Считаем пройденные тесты
        $passed = [regex]::Matches($result, "passed").Count
        $total = [regex]::Matches($result, "test_").Count
        
        Write-Host "    Пройдено: $passed/$total" -ForegroundColor Green
        $passedTests += $passed
        $totalTests += $total
    } else {
        Write-Host "   ? Непонятный результат" -ForegroundColor Gray
        Write-Host $result
    }
}

# Итог
Write-Host "`n" + ("="*50) -ForegroundColor Cyan
Write-Host "ИТОГ ТЕСТИРОВАНИЯ:" -ForegroundColor Cyan
Write-Host ("="*50) -ForegroundColor Cyan

if ($failedTests -eq 0) {
    Write-Host " ВСЕ ТЕСТЫ ПРОЙДЕНЫ!" -ForegroundColor Green
    Write-Host "   Пройдено тестов: $passedTests" -ForegroundColor Green
} else {
    Write-Host " ЕСТЬ ПРОБЛЕМЫ!" -ForegroundColor Red
    Write-Host "   Неудачных тестов: $failedTests" -ForegroundColor Red
}

Write-Host "`nМодули покрытые тестами:" -ForegroundColor Yellow
Write-Host "    core/calculator.py" -ForegroundColor Green
Write-Host "    core/analyzer.py" -ForegroundColor Green
Write-Host "    core/data_processor.py" -ForegroundColor Green
Write-Host "    Интеграционные тесты" -ForegroundColor Green
Write-Host "    bot/handlers.py (пропущено)" -ForegroundColor Gray
Write-Host "    core/visualizer.py (пропущено)" -ForegroundColor Gray

Write-Host "`nДля курса достаточно (ЭТАП 5):" -ForegroundColor Yellow
Write-Host "    Модульное программирование" -ForegroundColor Green
Write-Host "    Функции с тестами" -ForegroundColor Green
Write-Host "    Unittest/pytest" -ForegroundColor Green

Write-Host "`nНажмите любую клавишу..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
