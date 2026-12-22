![second city zoning](https://raw.githubusercontent.com/datamade/second-city-zoning/main/images/screenshot-1.png)

# 2nd City Zoning

2nd City Zoning is an interactive map that lets you:

-   find out **how your building is zoned**
-   learn **where to locate your business**
-   explore **zoning patterns** throughout the city

To make Chicago’s zoning code digestible by humans, we took inspiration
from one of our favorite games: [Sim City 2000](http://en.wikipedia.org/wiki/SimCity_2000). It started with the color scheme and from there we got a little carried away. Graphics, sounds, music, oh my.

2nd City Zoning is entirely [open
source](http://secondcityzoning.org/about#code) and built with [open data](http://secondcityzoning.org/about#data).

## Running locally

```bash
git clone git@github.com:datamade/second-city-zoning.git
cd site_template
gem install jekyll
jekyll serve -w
  
```

Then navigate to http://localhost:5000/

### Run in a Docker container

If you have Docker installed, can avoid some of the hassle of installing Jekyll and/or Ruby by pulling from the offical Jekyll image, installing dependancies, and serving locally. 

This is especially handy if you're on Windows machine:

```bash
docker compose up
```

## Dependencies

* [Jekyll](http://jekyllrb.com)
* [MapLibre-GL JS](https://maplibre.org/maplibre-gl-js/docs/)
* [jQuery](http://jquery.org)
* [jQuery Address](http://www.asual.com/jquery/address)
* [Bootstrap](http://getbootstrap.com)

## Updating Zoning data

The City of Chicago publishes its latest Zoning information on an ArcGIS server. Here are the steps to update this site, which we do annually. Replace `YYYY-MM-DD` with the date you download the data.

1. Install [`pyesridump`](https://github.com/openaddresses/pyesridump) (`pip install esridump` or `pipx install esridump`). Note that the command it installs is `esri2geojson`, not `esri-dump` (that's a different, Node-based tool).
2. Download the full dataset into the `/data` folder:

   ```bash
   esri2geojson https://gisapps.cityofchicago.org/arcgis/rest/services/ExternalApps/Zoning/MapServer/1 data/chicago-zoning-YYYY-MM-DD.geojson
   ```

3. Simplify the geometries and keep only the properties the site uses: `zone_type`, `zone_class` and `ordinance_num`. The city's server returns these field names in uppercase, but the site expects lowercase, so rename them in the same step. We use a simplification tolerance of `0.00003`.

   ```bash
   ogr2ogr -f GeoJSON data/chicago-zoning-YYYY-MM-DD-simple.geojson data/chicago-zoning-YYYY-MM-DD.geojson \
     -simplify 0.00003 \
     -sql 'SELECT ZONE_TYPE AS zone_type, ZONE_CLASS AS zone_class, ORDINANCE_NUM AS ordinance_num FROM "chicago-zoning-YYYY-MM-DD"'
   ```

4. Gzip the simplified file, keeping the uncompressed copy:

   ```bash
   gzip -9 -k data/chicago-zoning-YYYY-MM-DD-simple.geojson
   ```

5. Update the file path passed to `loadFromGzip` in `js/MapLibreLib.js` to point to the new `.geojson.gz` file.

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
