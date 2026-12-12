#!/bin/sh
npm run build && rsync -a out/ server:/var/www/
