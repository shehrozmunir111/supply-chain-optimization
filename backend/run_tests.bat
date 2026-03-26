@echo off
echo ========================================
echo Running All Tests Individually
echo ========================================
echo.

setlocal enabledelayedexpansion

set PASSED=0
set FAILED=0
set TOTAL=0

for %%f in (tests\test_*.py) do (
    echo.
    echo Running: %%f
    echo ----------------------------------------
    python -m pytest "%%f" -v --tb=short
    if !errorlevel! equ 0 (
        set /a PASSED+=1
    ) else (
        set /a FAILED+=1
    )
    set /a TOTAL+=1
)

echo.
echo ========================================
echo Test Summary
echo ========================================
echo Total test files: !TOTAL!
echo Passed: !PASSED!
echo Failed: !FAILED!
echo ========================================

if !FAILED! gtr 0 (
    exit /b 1
)
exit /b 0
