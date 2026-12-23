![second city zoning](https://raw.githubusercontent.com/datamade/second-city-zoning/main/images/screenshot-1.png)

# 2nd City Zoning

2nd City Zoning is an interactive map that lets you:

-   find out **how your building is zoned**
-   learn **where to locate your business**
-   explore **zoning patterns** throughout the city

To make Chicago’s zoning code digestible by humans, we took inspiration
from one of our favorite games: [Sim City 2000](https://en.wikipedia.org/wiki/SimCity_2000). It started with the color scheme and from there we got a little carried away. Graphics, sounds, music, oh my.

2nd City Zoning is entirely [open
source](http://secondcityzoning.org/about#code) and built with [open data](http://secondcityzoning.org/about#data).

## Running locally

The map's zoning data isn't committed to the repository. Before running the site, download the latest version from GitHub releases (see [Updating Zoning data](#updating-zoning-data)):

```bash
curl -fsSL -o data/chicago-zoning-simple.geojson.gz https://github.com/datamade/second-city-zoning/releases/latest/download/chicago-zoning-simple.geojson.gz
```

Then:

```bash
git clone git@github.com:datamade/second-city-zoning.git
cd site_template
gem install jekyll
jekyll serve -w
  
```

Then navigate to http://localhost:5000/

### Run in a Docker container

If you have Docker installed, can avoid some of the hassle of installing Jekyll and/or Ruby by pulling from the official Jekyll image, installing dependencies, and serving locally. 

This is especially handy if you're on Windows machine:

```bash
docker compose up
```

## Dependencies

* [Jekyll](http://jekyllrb.com)
* [MapLibre-GL JS](https://maplibre.org/maplibre-gl-js/docs/)
* [jQuery](http://jquery.org)
* [jQuery Address](http://www.asual.com/jquery/address)
* [Bootstrap](https://getbootstrap.com)

## Updating Zoning data

The City of Chicago publishes its latest zoning information on an [ArcGIS server](https://gisapps.cityofchicago.org/arcgis/rest/services/ExternalApps/Zoning/MapServer/1). A GitHub Action ([`.github/workflows/update-zoning-data.yml`](.github/workflows/update-zoning-data.yml)) checks it every Monday morning and, when the data has changed, publishes it as a [GitHub release](https://github.com/datamade/second-city-zoning/releases) and rebuilds the site.

The Action runs [`scripts/update_zoning_data.py`](scripts/update_zoning_data.py), which:

1. Downloads every zoning district using [`pyesridump`](https://github.com/openaddresses/pyesridump).
2. Simplifies the geometries with a tolerance of `0.00003`, and keeps only the properties the site uses: `zone_type`, `zone_class` and `ordinance_num`. The city's server returns these field names in uppercase, and the script lowercases them, which is what the site expects.
3. Checks that the result looks complete, and stops without changing anything if it doesn't.
4. Compares the result with the latest release. If nothing has changed, it stops there.
5. Otherwise, writes `data/chicago-zoning-simple.geojson.gz`.

The Action then publishes that file as a release tagged `data-YYYY-MM-DD`, and calls a Netlify build hook (stored in the `NETLIFY_BUILD_HOOK` repository secret) to rebuild the site. When Netlify builds the site, [`netlify.toml`](netlify.toml) downloads the file from the latest release into `data/`, so the map always loads `/data/chicago-zoning-simple.geojson.gz`. That file is not committed to the repository.

At the end of every successful run, whether or not the data changed, the Action also uploads `last-checked.json` to the latest release and rebuilds the site. Netlify downloads it into `_data/`, and the map's footer uses it to show the "Data accurate as of" date. If a run fails, the date isn't updated.

To publish an update right away, use **Run workflow** on the [Action's page](https://github.com/datamade/second-city-zoning/actions/workflows/update-zoning-data.yml). To roll back a bad update, delete the newest release and rebuild the site on Netlify.

To run the script locally:

```bash
pip install -r scripts/requirements.txt
python scripts/update_zoning_data.py
```

## Team

* Derek Eder
* Juan-Pablo Velez
* Monkruman St. Jules

## Errors / Bugs

If something is not behaving intuitively, it is a bug, and should be reported.
Report it here: https://github.com/datamade/second-city-zoning/issues


## Note on Patches/Pull Requests
 
* Fork the project.
* Make your feature addition or bug fix.
* Commit, do not mess with rakefile, version, or history.
* Send a pull request. Bonus points for topic branches.

## Copyright

Copyright (c) 2013-2025 Derek Eder and Juan-Pablo Velez of Open City. Released under the MIT License.

[See LICENSE for details](https://github.com/datamade/second-city-zoning/blob/master/LICENSE)
