# Flight Delay Board

Android and Windows app for US domestic flights: delay chance from recent flight history and the live weather forecast, a rotatable 3D chart and rough exhaust gases.

## Build with GitHub Actions
1. **Add file → Create new file**, name it `.github/workflows/build.yml`, paste `build.yml`, commit.
2. Open **Actions**. The `model` job downloads data and trains; then `android-apk` and `windows-exe` are built.
3. Run the workflow again every month to refresh the model.

## Data
- Flights: US Bureau of Transportation Statistics, last 12 available months, 30 busy airports.
- Weather: [Open-Meteo](https://open-meteo.com/) (CC BY 4.0). The free API is for non-commercial use only: no ads or subscriptions.

## Equations
```math
p=\frac{1}{1+e^{-F(x)}}\qquad F(x)=F_0+\sum_{m=1}^{M} f_m(x)\qquad \mathrm{Brier}=\frac1n\sum_{i=1}^{n}(p_i-y_i)^2
```
```math
2\,C_{12}H_{26}+37\,O_2\rightarrow 24\,CO_2+26\,H_2O
```

## Limits
The model learns from recorded weather but the app uses forecasts, so far-off dates are less reliable. It does not know about air traffic control, crew or aircraft problems. Accuracy figures are shown inside the app.

## Version 2.1
- Punjabi (ਪੰਜਾਬੀ) and English, switch at the top right. Punjabi is chosen automatically on Punjabi phones.
- Best departure time this week, from the 7-day hourly grid.
- Recent checks (last 5), tap one to run it again. The last flight is remembered.
- Share result button (system share sheet, or copy on Windows).

## Version 2.2
- Same route, other airlines: the 8 lowest-delay airlines for your route and times.
- Weather warnings for strong wind or gusts, snow and heavy rain.
- Add to calendar: downloads a .ics file for your flight (desktop browsers and Windows app).

## Version 2.3
- Only two builds are produced: the Android APK (FlightDelayBoard-Android-APK) and the Windows EXE (FlightDelayBoard-Windows-EXE). Nothing else is published.
- Android: the Share button opens the phone's own share sheet.
- Build step fails loudly if an APK or EXE is missing.

## Version 2.4
- Android: Add to calendar opens the phone's calendar app with the flight filled in (no extra permission). Overnight arrivals roll to the next day.
- Verdict colour: green under 20%, amber under 40%, red above.
- The best-hour line says when a better time than yours exists.

## Version 2.5
- Optional flight number: shown in recent checks and used as the calendar event title.
- Tap the "best departure time" line to run the check at that time.

## Version 2.6
- Calmest day this week: the day with the lowest average delay chance across its departure hours.

## Version 2.7
- Your time, day by day: delay chance for your chosen departure and arrival on each of the next 7 days.

## Version 2.8
- Beep when a check finishes (on by default, switch off under the button). Uses the phone's or computer's built-in sound, no file needed.
- Clear recent checks button.

## Version 2.9
- Export recent checks as a CSV file (on Android, opens the share sheet).

## Version 2.10
- Text size buttons (A− / A+), remembered between visits.

## Version 2.11
- Light and dark theme, remembered between visits.

## Version 2.12
- Live status button: opens the live flight page for the flight number (type one first).

## Version 2.13
- Optional note for each check, shown in the CSV export and restored when you tap a recent check.

## Version 2.14
- "How this number works" section explaining what the delay chance means and what it does not cover.

## Version 2.15
- Favourite routes: save up to 6 routes and tap one to fill in the form.

## Version 2.16
- Default airline setting, used when the form opens without a recent flight.

## Version 2.17
- Countdown to departure for the chosen date and time, updated every minute.

## Version 2.18
- Estimated flight time for the route, with a warning when the entered arrival time looks too early for the distance.

## Version 2.19
- Backup settings (favourites, recent checks, language, theme, text size, beep, default airline) to a file, and restore from it.

## Version 2.20
- Weekday names next to dates in the day-by-day table and the calmest-day line.
- On Android the restore-from-file control is hidden (the backup is shared instead).

## Version 2.21
- Optional connection time: a rough warning on whether the layover is tight for the delay chance (a guide, not a guarantee).

## Version 2.22
- Quick departure buttons: Morning (07:00), Afternoon (13:00), Evening (18:00).

## Version 2.23
- Reset saved data: tap twice within 4 seconds to erase favourites, history, settings and the last flight.

## Version 2.24
- Print or save as PDF (desktop browser and Windows app). Buttons and lists are left off the printed page.

## Version 2.25
- Light or dark theme follows the phone or computer setting until you pick one with the button.

## Version 2.26
- Compare favourites at your time: one table with the delay chance of every saved favourite route for the chosen date and times.

## Version 2.27
- Hindi (हिन्दी) language option, alongside English and Punjabi. Any text not yet translated falls back to English.
- Airport names shown under the form.
- Clothing tips when the forecast is very cold (under 5 °C) or very hot (over 32 °C) at either end.
- Delay chance trend chart from recent checks.
- The model refreshes automatically on the 1st of each month (GitHub Actions schedule), and can still be run by hand.

## Version 2.28
- Remind me 3 hours before departure. On Android it sets an alarm in the phone's clock app (clock apps only accept times within 24 hours, so set it on the day). On desktop it shows a notification while the page stays open.
- Real-time flight status is not included: use the Live status button, which opens the flight's page.

## Version 2.29
- Tap a day in the day-by-day table to check that date.

## Version 2.30
- Swap airports button (for the return flight).

## Version 2.31
- Airline full names shown under the form (for example AA = American Airlines).

## Version 2.32
- Pressing Enter in the time, number, flight number or note fields runs the check.

## Version 2.33
- The check button is disabled while a check is running, so repeated taps do not clash.

## Version 2.34
- Fixed: the chosen language (English or Hindi) is now kept after reopening.
- Fixed: countdown, reminder, calendar and flight-time warning use each airport's time zone.
- Fixed: Android reminder was missing the alarm permission.
- Fixed: Live status opens in the phone's browser, not inside the app.
