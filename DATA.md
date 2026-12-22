# Watchlist sources and reuse

The CSV contains 199 curated selections. The project’s original draft predates the IMDb matching step used in earlier versions. This edition uses 194 title and year pairs from that draft. The draft is an editorial list, and those 194 pairs have not all been independently fact-checked. The descriptions are original editorial notes.

Five records use these references for the title and release year.

| Film | Year | Reference |
| --- | --- | --- |
| Operation Christmas Drop | 2020 | [Netflix](https://www.netflix.com/title/81026186) |
| A Paris Christmas Waltz | 2023 | [Great American Family](https://www.greatamericanfamily.com/movie/a-paris-christmas-waltz/) |
| The Nine Lives of Christmas | 2014 | [Hallmark+](https://www.hallmarkplus.com/details/VIDEO/item/MOVINA031774/the-nine-lives-of-christmas) |
| Santa Baby 2: Christmas Maybe | 2009 | [Film reference](https://en.wikipedia.org/wiki/Santa_Baby_2%3A_Christmas_Maybe) |
| Christmas in the Clouds | 2001 | [Sundance premiere year](https://en.wikipedia.org/wiki/Christmas_in_the_Clouds) |

The starter file leaves IMDb URLs blank. Each search link uses the movie title, and visitors can enter their own links for locally added movies. No IMDb dataset download is needed. See IMDb’s [linking guidelines](https://help.imdb.com/article/imdb/general-information/how-do-i-link-to-a-specific-page-on-your-site/GTRTF6K8UA9JP9QQ) and [dataset restrictions](https://help.imdb.com/article/imdb/general-information/can-i-use-imdb-data-in-my-software/G5JTRESSHJBBHTGX).

The MIT license covers the software. It excludes the CSV, editorial notes, movie selection and embedded copies of that content. No license to third-party material is granted. For a separate distribution, supply your own list or confirm the rights for the content you use. Earlier Git revisions contain direct IMDb links and the original deployment’s form address.

## Poster thumbnails

The title and year pairs in `build/posters.json` map to poster identifiers matched through Stremio’s Cinemeta catalog. The hosted watchlist serves the starter thumbnails from the same site. The default source build requests them from `images.metahub.space` as rows approach the screen. For a local addition, supplying an IMDb link enables the same lookup using the title ID. When a browser requests a remote image, the provider receives the requested ID and normal network information such as your IP address. The request omits the page referrer, ratings and watch history.

The starter CSV contains no poster images or identifiers. Artwork remains the property of its respective rights holders and is excluded from the MIT license. Availability may change. Confirm usage rights for your own deployment.
