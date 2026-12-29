# ONLYOFFICE NoTelemetry · experimental desktop source build

[English](#english) · [Русский](#russian)

<a id="english"></a>

## English

This independent project modifies the desktop editor for Windows and Linux x64. It is separate from the [plugin collection](https://github.com/Elnur-Moldoshev8814/onlyoffice.github.io). **Experimental Windows x64 build. No Linux editor binary has been tested.** Keep your existing editor until you have tested a new build on copies of your files.

[DesktopEditors f05b3334](https://github.com/ONLYOFFICE/DesktopEditors/tree/f05b333402617733e8ed226c00fbfd53cfb1a1fe) is the baseline. [sources.json](sources.json) pins nine public repositories. [prepare.py](prepare.py) downloads those revisions and applies [six patches](patches). This avoids maintaining multiple copies of the upstream history. Downloads and third-party build dependencies require internet access. The upstream build may install system dependencies on Linux. Use an isolated build environment.

### Windows ZIP

[Download Windows x64 preview (828 MB)](https://github.com/Elnur-Moldoshev8814/ONLYOFFICE-NoTelemetry/releases/download/v10.0.0-local.1/OfficeLocal-windows-x64.zip) · [SHA-256](https://github.com/Elnur-Moldoshev8814/ONLYOFFICE-NoTelemetry/releases/download/v10.0.0-local.1/OfficeLocal-windows-x64.zip.sha256)

Extract the entire archive to a short local path. Run `Install.exe` alongside the `editor` directory. The unsigned installer includes Python. Select a new installation folder (default `%LOCALAPPDATA%\Programs\OfficeLocal`). Leave **Online templates** unchecked to stay offline. Launch `DesktopEditors.exe` in the installed directory. Keep Microsoft Visual C++ x64 runtime libraries available. Do not run this build from the ZIP. Installation does not register file types or shortcuts. Settings use a separate OfficeLocal profile. To remove this copy, close it and remove only its installation folder. Keep your profile if it contains recovery files.

On Windows x64, launch `DesktopEditors.exe`. The internal `editors.exe` depends on paths set by the launcher. We entered a mixed Cyrillic and Latin sentence, saved using Ctrl+S, compared the DOCX XML with the original sentence, closed the tab and verified the text after reopening. Ctrl+P with Microsoft Print to PDF produced one page. The rendered text matched visually, but pypdf could not extract searchable text. A physical printer was not tested. The independent converter checks are available via `python smoke.py INSTALLED_FOLDER`.

During 228 seconds of opening, editing, saving, printing and reopening, 796 process-filtered netstat samples showed no TCP or UDP entries for this test installation. Sampling started after startup. It can miss short connections, DNS handled by other processes and background OS traffic. This is not a guarantee of zero telemetry. The published preview predates the latest Linux patches and the fix to the Russian console installer prompt. The graphical checkbox works independently.

### Runtime policy

| Area | Changes |
| --- | --- |
| Editor diagnostics | Disable SDK client-log transport, timing message formatting and memory reporting. Remove analytics entries in six web build configurations. |
| Desktop | Disable AI, add-ons, cloud navigation, update integration and external URL handling. Remove the marketplace, bundled plugins, provider manifests and update service from packaging. Disable profile plugin discovery. |
| Network | Reject standard web requests in the embedded Chromium handler, suppress background network services and disable native file transfers. Linked remote images and online functions may stop working. |
| Templates | Local document creation stays available. The installer defaults to offline. With online templates enabled, a manual click opens [the official catalog](https://templates.onlyoffice.com/) in the system browser. No automatic template iframe or startup probe. Download a template in the browser, then open the saved file locally. |

A browser visit reveals normal web request data to that site. The optional catalog does not require unblocking the office executable. These changes do not constitute a system firewall or proof of zero traffic. Separate processes, libraries, crashes and OS services require independent testing. Existing firewall rules tied to another installation path do not cover a new copy. Install security fixes manually. macOS is outside the build targets.

### Build and install

Use a clean directory, Python 3.10+, Git and a current Node.js with npm. Review [upstream dependencies](https://github.com/ONLYOFFICE/build_tools/tree/5a1f4bf174a4c8fe927625d7aba02e6306552446) first. Upstream recommends 100 GB of disk space for Ubuntu. On Windows, use a short source path and a Visual Studio x64 Developer PowerShell with the C++ tools and Qt 5 MSVC x64. Include Perl and the Python launcher (py.exe) on PATH. Adjust the example paths. The scripts are under development.

```sh
git clone https://github.com/Elnur-Moldoshev8814/ONLYOFFICE-NoTelemetry.git
cd ONLYOFFICE-NoTelemetry
```

Ubuntu 24.04 x64

```sh
python3 build.py ~/oo-src
python3 install.py ~/oo-src/build_tools/out/linux_64/onlyoffice/desktopeditors ~/Apps/OfficeLocal
~/Apps/OfficeLocal/start-offline.sh
```

Windows x64

```powershell
python build.py F:\oo-src --qt F:\Qt\5.15.2 --vc "$env:VSINSTALLDIR\VC\Auxiliary\Build"
python install.py F:\oo-src\build_tools\out\win_64\onlyoffice\DesktopEditors "$env:LOCALAPPDATA\Programs\OfficeLocal"
& "$env:LOCALAPPDATA\Programs\OfficeLocal\DesktopEditors.exe"
```

For a graphical installer after compilation, run `python setup.py` (`python3 setup.py` on Ubuntu with `python3-tk`). Select the compiled folder and a new destination. Leave **Online templates** unchecked for offline use.

The installer requires an already compiled folder. At the prompt press Enter for offline or type `y` for browser access to templates. For noninteractive installation append `--templates off` or `--templates on`. The destination must be new. No file associations, firewall changes, administrative installation, or removal of existing editors. Close all editor windows before testing a second build. Do not run upstream update commands on the patched checkout.

### Void Linux x86_64

Target **Void glibc**. Build on Ubuntu and transfer the extracted Linux package with its executable permissions intact, or extract the tar.gz on Void. The Ubuntu build automation uses apt and should not run directly on Void. Use Python 3 and `python3 install.py ./editor "$HOME/Apps/OfficeLocal"`. Launch with `"$HOME/Apps/OfficeLocal/start-offline.sh"` from a graphical session. Install only a trusted local build. The installer uses `ld-linux-x86-64.so.2 --list` to check the executables, Qt XCB plugin and CEF if present. Resolve any reported missing libraries with XBPS. This does not verify graphical startup or all dynamically loaded plugins.

The [Void CI job](.github/workflows/check.yml) compiles the patched C++ file transfer worker, thread monitor and synchronization primitives from pinned ONLYOFFICE sources using the native compiler in [Void glibc and musl containers](https://github.com/void-linux/void-containers). Linux uses a local failure backend instead of calling external transfer tools. The test checks rejection of downloads, file uploads and data uploads plus one error callback per operation. File removal is replaced by an abort in the test only.

The desktop still needs compatible CEF, Qt and converter libraries. A glibc binary cannot run directly on musl. See the [Void handbook](https://docs.voidlinux.org/installation/musl.html). No complete Linux desktop package is published.

#### Experimental XBPS packaging

On Void x86_64 glibc, run `python3 void-linux/package.py COMPILED_FOLDER NEW_REPO --templates off` to create an indexed local repository from a trusted compiled tree. Use `on` to build with the catalog. Choose one variant before installation. Both have the same package name. The script needs Python 3, XBPS and the runtime dependencies on the build machine. It checks shared libraries on that machine and does not resolve every target dependency. Use a disposable Void environment for testing. The package adds `office-local` and a desktop entry. CI installs and removes both variants with a synthetic payload and the real native test binary. It does not start the full GUI.

### Media modules

The installer and packager filter the raw build. They exclude Qt bearer discovery and VLC network access, device discovery, scrobbling, fingerprinting, control, capture and logging modules. The local filesystem input remains. Some media functions may be unavailable. Run the installed copy, not the unfiltered build directory.

### Packaging

After a successful build, run `python bundle.py COMPILED_FOLDER OUTPUT_FOLDER` on the target OS. Extract the resulting ZIP (Windows) or tar.gz (Linux) and run `python setup.py` from the extracted directory. The script requires Python with Tk. To include a Windows executable use `python -m PyInstaller --onefile --windowed --name Install setup.py` and append `--setup dist/Install.exe` to the bundle command. The bundled installer detects the `editor` folder. No network access is needed during installation. The Windows build targets the V8 library with four parallel jobs by default. Set `OFFICE_JOBS` to change this limit. The build itself downloads dependencies.

### Verification

- `python -m unittest -v` tests installer choices and rejection of incomplete packages using synthetic files.
- `python verify_patches.py` checks patches against original source files downloaded from the pinned revisions. These two checks run on Windows and Linux in [Actions](https://github.com/Elnur-Moldoshev8814/ONLYOFFICE-NoTelemetry/actions). CI also builds the patched start page and checks both template modes in Chrome with a simulated native bridge. It fails on unexpected page requests or an automatic catalog command. It does not compile the full native editor.
- `python prepare.py src` fetches and patches the sources without compiling. `python check_sources.py src` checks the changes and JavaScript syntax.
- Before distribution, validate opening, editing, saving, PDF export, printing and template selection on both systems. Monitor outgoing traffic during startup and file operations. Test an offline computer separately.

<a id="russian"></a>

## Русский

Независимая модификация настольного редактора для Windows и Linux x64. [Коллекция плагинов](https://github.com/Elnur-Moldoshev8814/onlyoffice.github.io) находится отдельно. **Экспериментальная сборка Windows x64. Готовый редактор Linux пока не проверен.** Сохраните установленный редактор и проверяйте новую сборку на копиях документов.

Основа — [DesktopEditors f05b3334](https://github.com/ONLYOFFICE/DesktopEditors/tree/f05b333402617733e8ed226c00fbfd53cfb1a1fe). В [sources.json](sources.json) закреплены версии девяти публичных репозиториев. [prepare.py](prepare.py) скачивает их и применяет [шесть патчей](patches). Интернет нужен для получения исходников и зависимостей. На Linux инструменты сборки могут устанавливать системные пакеты. Рекомендуется отдельная среда сборки.

### ZIP для Windows

[Скачать предварительную сборку Windows x64 (828 МБ)](https://github.com/Elnur-Moldoshev8814/ONLYOFFICE-NoTelemetry/releases/download/v10.0.0-local.1/OfficeLocal-windows-x64.zip) · [SHA-256](https://github.com/Elnur-Moldoshev8814/ONLYOFFICE-NoTelemetry/releases/download/v10.0.0-local.1/OfficeLocal-windows-x64.zip.sha256)

Полностью распакуйте архив в короткий локальный путь. Запустите `Install.exe` рядом с папкой `editor`. Установщик без цифровой подписи, Python встроен. Выберите новую папку (по умолчанию `%LOCALAPPDATA%\Programs\OfficeLocal`). Для автономной работы оставьте **Онлайн-шаблоны** выключенными. Откройте `DesktopEditors.exe` в папке установленной программы. Нужны библиотеки Microsoft Visual C++ x64. Из самого ZIP программу запускать нельзя. Установщик не регистрирует типы файлов и не создаёт ярлыков. Настройки сохраняются в отдельном профиле OfficeLocal. Для удаления закройте программу и удалите только папку установки. Сохраните профиль, если в нём есть файлы для восстановления.

В Windows x64 запускайте `DesktopEditors.exe`. Внутреннему файлу `editors.exe` нужны пути, которые задаёт программа запуска. В документ ввели строку с кириллицей и латиницей, сохранили через Ctrl+S, сверили XML внутри DOCX, закрыли вкладку и проверили текст после повторного открытия. По Ctrl+P через Microsoft Print to PDF получилась одна страница. При отрисовке текст визуально совпал, но pypdf не смог извлечь его для поиска. Физический принтер не проверяли. Отдельные тесты конвертера запускаются командой `python smoke.py ПАПКА_УСТАНОВКИ`.

За 228 секунд открытия, редактирования, сохранения, печати и повторного открытия в 796 замерах netstat не обнаружено записей TCP и UDP у процессов тестовой установки. Замеры начали после запуска. Они могут пропустить короткие соединения, DNS через другие процессы и фоновый системный трафик. Это не гарантирует полного отсутствия телеметрии. Опубликованная предварительная сборка вышла до последних правок Linux и исправления русской подсказки консольного установщика. Флажок графического установщика работает независимо.

### Изменения

- Отключена передача клиентских журналов, формирование сообщений о времени операций и отчётов о памяти. Из шести конфигураций веб-интерфейса убраны ссылки на аналитику.
- Отключены ИИ, дополнения, переходы в облака, автоматические обновления, обработка внешних ссылок и загрузка плагинов из профиля. Из упаковки исключены магазин, встроенные плагины, настройки облачных сервисов и служба обновлений.
- Обработчик Chromium отклоняет обычные веб-запросы. Ограничены фоновые сетевые службы и передача файлов через встроенный сетевой модуль. Картинки по внешним ссылкам и онлайн-функции могут не работать.
- Создание локальных документов доступно всегда. **Онлайн-шаблоны выключены по умолчанию.** При включении появляется кнопка для открытия [официального каталога](https://templates.onlyoffice.com/) в системном браузере. Скачайте шаблон в браузере и откройте локальный файл в редакторе. Фоновая проверка каталога и его автоматическая загрузка убраны.

Сайт получает обычные данные браузерного запроса. Снимать сетевую блокировку с редактора для каталога не требуется. Изменения не гарантируют отсутствие любого трафика. Отдельной проверки требуют другие процессы, библиотеки, отчёты о сбоях и системные службы. Правила брандмауэра для старого пути не распространяются на новую копию. Устанавливайте исправления безопасности вручную. Сборка для macOS не предусмотрена.

### Сборка и установка

Команды для обеих систем приведены [выше](#build-and-install). Нужны чистая папка, Python 3.10+, Git, Node.js и npm. Ознакомьтесь с [зависимостями проекта](https://github.com/ONLYOFFICE/build_tools/tree/5a1f4bf174a4c8fe927625d7aba02e6306552446). Для Ubuntu разработчики рекомендуют 100 ГБ диска. В Windows используйте короткий путь, Developer PowerShell x64 от Visual Studio, инструменты C++ и Qt 5 MSVC x64. Добавьте Perl и Python Launcher (py.exe) в PATH. Подставьте свои пути.

После компиляции откройте графический установщик командой `python setup.py` (в Ubuntu нужна команда `python3 setup.py` и пакет `python3-tk`). Выберите папку собранного редактора и новую папку установки. Для автономной работы оставьте флажок **Онлайн-шаблоны** снятым.

Сначала выполните `build.py`. Скрипту `install.py` нужна папка с уже скомпилированной программой. При установке нажмите Enter для автономного режима или введите `да` для каталога в браузере. Для установки без вопросов добавьте `--templates off` либо `--templates on`. Выберите новую папку. Установщик не удаляет старый редактор, не меняет ассоциации файлов и брандмауэр. Перед запуском новой сборки закройте старую. Не обновляйте исходники штатной командой upstream поверх патчей.

### Void Linux x86_64

Целевая система — **Void glibc**. Соберите редактор в Ubuntu и перенесите файлы с правами на исполнение или распакуйте tar.gz на Void. Скрипт сборки для Ubuntu использует apt, на Void его напрямую запускать не следует. Для установки нужен Python 3 и команда `python3 install.py ./editor "$HOME/Apps/OfficeLocal"`. В графическом сеансе запустите `"$HOME/Apps/OfficeLocal/start-offline.sh"`. Используйте только доверенную сборку. С помощью `ld-linux-x86-64.so.2 --list` установщик проверяет исполняемые файлы, плагин Qt XCB и CEF при наличии. Если не хватает библиотек, установите их через XBPS. Проверка не охватывает запуск графического интерфейса и все динамически загружаемые плагины.

[Проверка Void](.github/workflows/check.yml) компилирует изменённый модуль передачи файлов C++, монитор потоков и примитивы синхронизации из закреплённых исходников ONLYOFFICE системным компилятором в [контейнерах Void glibc и musl](https://github.com/void-linux/void-containers). В Linux вместо вызова внешних программ передача сразу завершается ошибкой. Тест проверяет отказ скачивания, отправки файлов и данных, а также один вызов обработчика ошибки для каждой операции. Только в тесте попытка удаления файла вызывает аварийное завершение.

Для всей программы ещё нужны совместимые библиотеки CEF, Qt и конвертера. Исполняемый файл glibc нельзя напрямую запустить на musl. См. [руководство Void](https://docs.voidlinux.org/installation/musl.html). Полноценный пакет редактора для Linux пока не опубликован.

#### Экспериментальная упаковка XBPS

В Void x86_64 glibc команда `python3 void-linux/package.py ПАПКА_СБОРКИ НОВЫЙ_РЕПОЗИТОРИЙ --templates off` создаёт индексированный локальный репозиторий из доверенной сборки. Для каталога выберите `on`. Вариант выбирают перед установкой, имя пакета у обоих одинаковое. Нужны Python 3, XBPS и библиотеки на машине сборки. Скрипт проверяет библиотеки на этой машине, но не определяет все зависимости целевой системы. Для тестов используйте отдельное окружение Void. Пакет добавляет команду `office-local` и пункт меню. В CI проверяются установка и удаление обоих вариантов на искусственном наборе файлов с настоящим тестовым двоичным файлом. Полный графический редактор в CI не запускается.

### Мультимедиа

Установщик и упаковщик исключают из исходной сборки обнаружение сети Qt и модули VLC для сетевого доступа, поиска устройств, передачи истории прослушивания, распознавания аудио, управления, захвата и ведения журналов. Чтение локальных файлов сохранено. Часть мультимедийных функций может быть недоступна. Запускайте установленную копию. Папка до упаковки ещё содержит эти модули.

### Упаковка

После успешной сборки выполните `python bundle.py ПАПКА_РЕДАКТОРА ПАПКА_РЕЗУЛЬТАТА` в целевой ОС. Распакуйте ZIP (Windows) или tar.gz (Linux) и запустите `python setup.py` из распакованной папки. Скрипту нужен Python с Tk. Чтобы добавить исполняемый установщик Windows, выполните `python -m PyInstaller --onefile --windowed --name Install setup.py` и добавьте `--setup dist/Install.exe` к команде упаковки. Установщик сам найдёт папку `editor`. При установке интернет не нужен. В Windows библиотека V8 по умолчанию собирается в четыре параллельных задания. Лимит меняется переменной `OFFICE_JOBS`. Сама сборка загружает зависимости из интернета.

### Проверки

- `python -m unittest -v` проверяет оба режима установки и отказ при неполном наборе файлов на тестовых данных.
- `python verify_patches.py` проверяет применение правок к оригинальным файлам. Оба теста запускаются в [Actions](https://github.com/Elnur-Moldoshev8814/ONLYOFFICE-NoTelemetry/actions) на Windows и Linux. Кроме того, CI собирает стартовую страницу и проверяет оба режима в Chrome с имитацией связи с редактором. Неожиданные сетевые запросы страницы и автоматическое открытие каталога вызывают ошибку теста. Полная компиляция редактора в проверки не входит.
- `python prepare.py src` скачивает исходники и применяет правки без компиляции. `python check_sources.py src` проверяет правки и синтаксис JavaScript.
- Перед распространением проверьте открытие, редактирование, сохранение, экспорт PDF, печать, доступ к шаблонам и сетевую активность на обеих ОС. Повторите проверку без интернета.

## License / Лицензия

[AGPL v3](LICENSE). Original project, author credits, third-party notices and trademark terms are described in [UPSTREAM.md](UPSTREAM.md) and the component repositories. This is an unofficial modification. Preserve legal notices and provide the corresponding sources when distributing builds.

