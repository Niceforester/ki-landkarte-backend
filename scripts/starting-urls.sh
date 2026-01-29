#!/bin/bash
set -e

DEV_ENDPOINT="http://localhost:8000/user/company/register"
PROD_ENDPOINT="https://sp26.imn.htwk-leipzig.de/api/user/company/register"


usage() {
  cat <<EOF
Usage: $0 [--dev | --prod] [--help]
  --dev     Set ENDPOINT to the development endpoint
  --prod    Set ENDPOINT to the production endpoint
  --help    Show this help
EOF
}

if [ "${#@}" -eq 0 ]; then
  echo "Error: no flag provided."
  usage
  exit 2
fi

case "$1" in
  --dev)
    ENDPOINT="$DEV_ENDPOINT"
    ;;
  --prod)
    ENDPOINT="$PROD_ENDPOINT"
    ;;
  --help|-h)
    usage
    exit 0
    ;;
  *)
    echo "Error: unknown option: $1"
    usage
    exit 2
    ;;
esac

URLS="
https://silicon-saxony.de/unsere-mitglieder/mitgliederliste/
https://it-mitteldeutschland.de/mitglieder/
https://www.zeitwert-service.com/
https://sedenius.com/
https://www.rooom.com
https://www.kupper-it.com/
https://www.e-dox.ag/
https://ccc-software.de/
https://www.cyface.de/
https://www.adesso.de
https://bioncart.com/
https://cancilico.com/
https://www.cgi.com/de/de
https://www.communardo.de/
https://www.telekom-mms.com/
https://erzm-tech.com/home.html
https://fastbreak.one/
https://www.enas.fraunhofer.de/
https://www.iais.fraunhofer.de/
https://www.gigahertz.ventures/
https://katana-labs.com/
https://linopro.de/
https://madis.hu/
https://www.mercuryeng.com/
https://www.pre-se.com/
https://www.queo-valuetec.com/
https://raeumlich.studio/en/
https://www.sap.com/germany/index.html?geotargeting_redirect=true
https://spinncloud.com/
https://staffbase.com/
https://supratix.com/
https://www.text2knowledge.de/de
https://techifab.com/
https://tu-dresden.de/ing/informatik/smt/st
https://www.voiceinterconnect.de/en/
https://www.vor-dresden.de/
https://wavelens.io/de/
https://10xstudio.co/
https://denkweit.com/en
https://www.ifesca.de/
https://enode.ai/
https://wandelbots.com
https://www.linguwerk.de
https://avantgarde-labs.com
https://www.we-do.ai
https://sensape.com
https://www.appsfactory.de
https://www.eccenca.com
https://www.ipoque.com
https://www.symate.de
https://peerox.de
https://www.kiwigrid.com
https://www.baselabs.de
https://fdtech.de
https://www.sellium.ai
https://www.navimatix.de
https://spleenlab.ai
https://ai-ui.ai
https://denkweit.com
https://ai-dt.de
https://www.tu-ilmenau.de/
https://www.uni-weimar.de/de/universitaet/start/
https://www.goepel.com/
https://enginsight.com/de/
https://www.batix.de/
https://www.drehtechnik-jakusch.de/
https://www.dataroxs.de/
https://www.hs-schmalkalden.de/
https://phnxalpha.de/
https://www.iff.fraunhofer.de/
https://www.hs-harz.de/
https://www.ovgu.de/
https://webapps.ipk-gatersleben.de/lailaps/app
https://www.alba.info/
https://www.gisa.de/
https://www.eset.com/us/
https://absolut-projekt.de/
https://www.optimax-energy.de/
https://www.stroeer.de/
https://levelbuild.com/
https://hybeam.io/
https://mitteldeutsche-it.de/
https://www.wandelbots.com/
https://www.robotron.de/
https://www.xenon-automation.com/
https://www.regiocom.com/home
https://www.cloudandheat.com/
https://www.spinlab.co/startups
https://scads.ai/
https://optonet-jena.de/mitglieder/
https://www.fida.de/
https://smile.uni-leipzig.de/startups/
"


for URL in $URLS; do
  echo -e "Verarbeite: $URL"

  curl -X POST "$ENDPOINT" \
       -H "Content-Type: application/json" \
       -d "{\"urls\": [\"$URL\"]}"

  echo

  # due to rate limiting (1 request per 10 sec + buffer)
  sleep 11
done
