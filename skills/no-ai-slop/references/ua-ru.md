# Ukrainian and Russian: worked fixes

Optional. Load this file when the draft is in Ukrainian or Russian. The greppable half lives in
`packs/ua.txt` and `packs/ru.txt`; `scripts/slop_grep.py` loads both automatically for a file
where 30% or more of the words are Cyrillic. This file is the half a script cannot see.

## Why the word list is not enough

A draft can hit zero banned tokens and still read as machine-written, because slop lives in shape
more than vocabulary. Every "slop" example below passes the grep.

## The patterns, in these languages

| Pattern | Ukrainian | Russian | Fix |
|---|---|---|---|
| Binary contrast | «Це не X. Це Y.» · «Питання не в X, а в Y» · «не просто X, а Y» | «Это не X. Это Y.» · «Дело не в X, а в Y» | State Y. |
| Throat-clearing | «Ось у чому річ» · «Скажу чесно» · «Давай начистоту» | «Вот в чём дело» · «Скажу честно» | Delete, start with the claim. |
| Faux-insight | «Про це мало хто говорить» · «Ось чого тобі не скажуть» | «Об этом мало кто говорит» · «Большинство это пропускает» | Delete the setup, keep the claim. |
| Colon reveal | «Деталь, яка все вирішує: окремий агент це оцінює» | «Главная фишка: он учится» | Plain sentence. |
| Superficial analysis | «що підкреслює…» · «демонструючи…» · «що свідчить про…» | «что подчёркивает…» · «демонстрируя…» | Replace with the consequence. |
| Puffery | «знакова подія» · «важливий крок» · «закріплює позиції» | «знаковое событие» · «важный шаг» | State the fact. |
| Metadiscourse | «і це важливіше, ніж здається» · «зверни увагу» · «іншими словами» | «и это важнее, чем кажется» · «обрати внимание» | Delete. |
| Weasel attribution | «експерти кажуть» · «дослідження показують» · «багато хто вважає» | «эксперты говорят» · «исследования показывают» | Name the source or cut the claim. |
| Fake-profound kicker | final aphorism as the moral | same | Delete, end on the last concrete line. |
| Recap ending | «Отже» · «Підсумок» · «Загалом» | «Итого» · «Таким образом» · «В итоге» | End on the takeaway or next action. |

## The dash is grammar here

In Ukrainian and Russian the long dash is the copula: «Агент — це файл», «Агент — это файл». Counting it would fail every correct sentence, so the script
counts dashes only on Latin-script lines and returns Cyrillic-line dashes as a warning with a
count. Read those by hand for cascades: three dashes in one sentence is still a tell, it is just
not a mechanical one.

Inside a Cyrillic file a line counts as English only when it holds a run of 3 or more Latin words
and no Cyrillic word. «Output — 80%» on a Ukrainian slide stays Ukrainian.

## Worked fixes

Invented examples on a bakery newsletter. The slop column passes the grep without packs and
fails or warns once a pack is loaded where noted.

| Slop | Pattern | Fixed |
|---|---|---|
| «Це не про борошно. Це про час.» | binary contrast | «Тісто стоїть 18 годин, і це видно на зрізі.» |
| «Про це мало хто говорить, але 40% хліба ми печемо вночі.» | faux-insight setup (grep: `phrases`) | «40% хліба ми печемо вночі.» |
| «І це змінює все.» | fake-profound kicker | Delete. End on the line with the number. |
| «Отже, підсумуємо: закваска потребує часу.» | recap ending (grep: `soft`) | End on what the reader does next: «Замовлення на суботу до четверга.» |
| «Дело в том, что мы реально буквально всё делаем руками.» | throat-clearing plus a cluster of three soft words (grep: hard `cluster`) | «Мы формуем каждый батон руками.» |

## Spoken scripts

Run with `--mode spoken`: a long dash in a script read aloud is a pause cue, not typography.
Spoken language earns more room for fragments and «просто», because that is how people talk. It
earns none for faux-insight setups: a listener hears the flattery.
