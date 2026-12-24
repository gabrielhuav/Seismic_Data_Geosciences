# Figures of the earlier manuscript and their working views

The gallery *Article figures* of the site opens, for each figure of the public
manuscript of 2026, the same view in the working application. The
[figure index](https://gabrielhuav.github.io/Seismic_Data_Geosciences/article-figures.html)
and the links in the captions of that Word and PDF lead to the same addresses.
There are eighteen: sixteen for the nine figures and two additional views.

| Figure | View |
| --- | --- |
| 1 | [Implemented design](https://gabrielhuav.github.io/Seismic_Data_Geosciences/?figure=1&lang=en) |
| 2 | [Home, heat map of four sources](https://gabrielhuav.github.io/Seismic_Data_Geosciences/?figure=2&lang=en) |
| 3 | [SSN, map of the source](https://gabrielhuav.github.io/Seismic_Data_Geosciences/?figure=3&lang=en) / [NRCan, time and coverage](https://gabrielhuav.github.io/Seismic_Data_Geosciences/?figure=3-time&lang=en) |
| 4A | [SSN, partial 2026, M ≥ 4.5](https://gabrielhuav.github.io/Seismic_Data_Geosciences/?figure=4a&lang=en) |
| 4B | [USGS, land of the United States](https://gabrielhuav.github.io/Seismic_Data_Geosciences/?figure=4b&lang=en) |
| 4C | [NRCan, land of Canada](https://gabrielhuav.github.io/Seismic_Data_Geosciences/?figure=4c&lang=en) |
| 4D | [Four catalogues, 2010–2025, M ≥ 4.5](https://gabrielhuav.github.io/Seismic_Data_Geosciences/?figure=4d&lang=en) |
| 5A | [Guerrero, SSN, 19,963 rows](https://gabrielhuav.github.io/Seismic_Data_Geosciences/?figure=regional-a&lang=en) |
| 5B | [California, USGS, 551 rows](https://gabrielhuav.github.io/Seismic_Data_Geosciences/?figure=regional-b&lang=en) |
| 5C | [Yukon, NRCan, 225 rows](https://gabrielhuav.github.io/Seismic_Data_Geosciences/?figure=regional-c&lang=en) |
| 5D | [Alaska, four catalogues, 1,112 rows](https://gabrielhuav.github.io/Seismic_Data_Geosciences/?figure=regional-d&lang=en) |
| Additional | [Guerrero, descriptive statistics of SSN](https://gabrielhuav.github.io/Seismic_Data_Geosciences/?figure=5&lang=en) |
| 6 | [Guerrero, enlarged map with the PB2002 plate boundaries](https://gabrielhuav.github.io/Seismic_Data_Geosciences/?figure=6&lang=en) |
| 7 | [Canada and Mexico compared, USGS](https://gabrielhuav.github.io/Seismic_Data_Geosciences/?figure=7&lang=en) |
| Additional | [Simple view](https://gabrielhuav.github.io/Seismic_Data_Geosciences/?figure=8&lang=en) |
| 8 | [Top 10 of four catalogues](https://gabrielhuav.github.io/Seismic_Data_Geosciences/?figure=9a&lang=en) |
| 9 | [Guerrero, historical proximity, SSN](https://gabrielhuav.github.io/Seismic_Data_Geosciences/?figure=9b&lang=en) |

The address of a view is stable and need not have the number of its figure.

## What a view restores

`system/dist/article-views.js` keeps the settings of every view: the catalogue
and its pinned snapshot, the hashes of the geographic index where it is used,
the filters, the section, the position of the map, English, the blue light
appearance and the controls of the guided and historical tools. The page then
loads the verified data and computes the result; no view shows a picture in
place of a working result. Figure 1 is an explanatory drawing, with a working
map in it; its source, map and output areas open their workspaces.

The identifier of the figure stays in the address while the view is restored and
when the page is loaded again. Changing a filter, moving the map or opening
another view leaves the figure, so that later changes do not carry its name. The
figure index restores the original state. When a source or a computation fails,
the page says it and shows no substitute.

The captures of the manuscript were made in English in a window of 1920 × 1080
pixels (1920 × 1400 for the drawing of the design, 1280 × 1080 for the regional
views), and their margins were cut. In a window of another size the same view
has another arrangement. The regional views ask for the years 2000–2026 and keep
the coverage that each source has: California 2020–2025; Alaska 739 rows of the
USGS in 2020–2025 and 373 of NRCan in 2000–2019; Yukon 2000–2019; SSN until
6 November 2026. No rows were added for missing years. The enlarged map of
Guerrero selects 203 rows of SSN on land, M ≥ 4.5, 2000–2026.

`node tests/test_article_views.cjs` checks every view: the geographic hashes, the
language and the number of selected rows.
