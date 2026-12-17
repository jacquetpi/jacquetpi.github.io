(function() {
var YEAR = new Date().getFullYear();

// All yearly figures are spread uniformly over the current year (naive extrapolation).
// Figures last checked: December 2026. Units in comments.
var MS_PER_YEAR = 365 * 24 * 60 * 60 * 1000;

// ICT sector emissions: 567 Mt CO2e in 2022 (ITU & World Bank, "Measuring the Emissions & Energy
// Footprint of the ICT Sector", 2024), still the latest sector-wide estimate.
var CO2_EMISSIONS_PER_MILLISECOND = 567000000 / MS_PER_YEAR; // t CO2e
var EQUIVALENCE_FLIGHT_PARIS_NY = 1.7; // t CO2e per Paris-NY round-trip ticket (unverified, kept)

// ICT use-stage electricity: ~1,150 TWh in 2025 (Ericsson Mobility Report / Malmodin et al.,
// ~1,100 TWh in 2024 + ~5%). In kWh.
var ELECTRICITY_CONSUMPTION_PER_MILLISECOND = 1150e9 / MS_PER_YEAR; // kWh
var EQUIVALENCE_FRENCH_PERSON = 2223; // kWh per French person per year (unverified, kept)

// Smartphones: 1.26 billion shipped in 2025 (IDC, January 2026).
var SMARTPHONE_SALES_PER_MILLISECOND = 1.26e9 / MS_PER_YEAR;
var WATER_PER_SMARTPHONE = 900; // L per device (unverified, kept; full supply-chain estimates reach ~12,760 L)

// PCs (desktops, notebooks, workstations): 284.7 million shipped in 2025 (IDC, January 2026).
var PC_SALES_PER_MILLISECOND = 284.7e6 / MS_PER_YEAR;
var WATER_PER_PC = 1500; // L per device (unverified, kept)

// E-waste: 62 Mt generated in 2022, 22.3% documented as formally collected and recycled
// (Global E-waste Monitor 2024, ITU & UNITAR).
var E_WASTE_PER_MILLISECOND = 62000000 / MS_PER_YEAR; // t
var E_WASTE_RECYCLING = 0.223;

// Copper used in ICT (unverified, kept): 20% of 5.18 Mt per year, ore grade 0.6%.
// For scale: world copper mine production was ~23 Mt in 2024 (USGS).
var COPPER_PER_MILLISECOND = 0.2 * 5180000 / MS_PER_YEAR; // t
var ORE_GRADE = 0.006;

// Bitcoin: 138 TWh per year (Cambridge Digital Mining Industry Report, 2025). In kWh.
var BITCOIN_ELEC_PER_MILLISECOND = 138e9 / MS_PER_YEAR; // kWh
// Visa: ~841,000 GJ of energy in 2023 (Visa sustainability disclosures, via Tracenable) = ~234 GWh.
var EQUIVALENCE_VISA = 841000 * 1e9 / 3.6e6; // kWh per year (1 GJ = 1e9 J, 1 kWh = 3.6e6 J)

// ChatGPT: 2.5 billion prompts per day (OpenAI, July 2025); ~0.34 Wh per average query
// (S. Altman, June 2025). Google search: ~0.3 Wh per query (Google, 2009).
var GPT_REQUEST_NUMBER_PER_MILLISECOND = 2.5e9 * 365 / MS_PER_YEAR;
var GPT_CONSUMPTION_PER_REQUEST = 0.34 / 1000; // kWh
var EQUIVALENCE_GOOGLE_REQUEST = 0.3 / 1000; // kWh

// Amazon: 6.9 billion parcels delivered in the US in 2025 (Pitney Bowes Parcel Shipping Index).
var AMAZON_ORDER_US_PER_MILLISECOND = 6.9e9 / MS_PER_YEAR;
var SHEIN_ORDER_PER_MILLISECOND = 320000000 / MS_PER_YEAR; // worldwide orders per year (unverified, kept)

// Hyperscale data centres: 1,360 at the end of 2025, +224 during 2025 (Synergy Research Group).
// Servers per data centre: 5,000 (rough assumption, kept).
var SERVERS_PER_DC = 5000;
var CLOUD_NEW_SERVER_PER_MILLISECOND = 224 * SERVERS_PER_DC / MS_PER_YEAR;
var CLOUD_TOTAL_SERVER = 1360 * SERVERS_PER_DC; // at the start of 2026
if (YEAR - 2026 > 0) CLOUD_TOTAL_SERVER = CLOUD_TOTAL_SERVER + (224 * SERVERS_PER_DC * (YEAR - 2026));

function getMillisecondsSinceNewYear() {
  var now = new Date();
  var startOfYear = new Date(now.getFullYear(), 0, 1);
  return now - startOfYear;
}

function calculateCumulativeMetrics(milliseconds) {
  var cumulativeCO2 = CO2_EMISSIONS_PER_MILLISECOND * milliseconds;
  var flightEquivalence = cumulativeCO2 / EQUIVALENCE_FLIGHT_PARIS_NY;
  var cumulativeElectricity = ELECTRICITY_CONSUMPTION_PER_MILLISECOND * milliseconds;
  var personEquivalence = cumulativeElectricity / EQUIVALENCE_FRENCH_PERSON;
  var cumulativeSmartphone = SMARTPHONE_SALES_PER_MILLISECOND * milliseconds;
  var cumulativeSmartphoneWater = cumulativeSmartphone * WATER_PER_SMARTPHONE;
  var cumulativePC = PC_SALES_PER_MILLISECOND * milliseconds;
  var cumulativePCWater = cumulativePC * WATER_PER_PC;
  var cumulativeEWaste = E_WASTE_PER_MILLISECOND * milliseconds;
  var cumulativeEWasteNonRecycled = cumulativeEWaste * (1 - E_WASTE_RECYCLING);
  var cumulativeCopper = COPPER_PER_MILLISECOND * milliseconds;
  var cumulativeCopperOre = cumulativeCopper * (1 / ORE_GRADE);
  var cumulativeElectricityBitcoin = BITCOIN_ELEC_PER_MILLISECOND * milliseconds;
  var visaEquivalence = cumulativeElectricityBitcoin / EQUIVALENCE_VISA;
  var cumulativeChatGPTRequest = GPT_REQUEST_NUMBER_PER_MILLISECOND * milliseconds;
  var cumulativeChatGPTElectricity = cumulativeChatGPTRequest * GPT_CONSUMPTION_PER_REQUEST;
  var googleEquivalence = cumulativeChatGPTRequest * EQUIVALENCE_GOOGLE_REQUEST;
  var cumulativeAmazon = AMAZON_ORDER_US_PER_MILLISECOND * milliseconds;
  var cumulativeShein = SHEIN_ORDER_PER_MILLISECOND * milliseconds;
  var cumulativeNewServer = CLOUD_NEW_SERVER_PER_MILLISECOND * milliseconds;
  var totalServer = CLOUD_TOTAL_SERVER + cumulativeNewServer;

  return {
    cumulativeCO2: Math.round(cumulativeCO2).toLocaleString(),
    flightEquivalence: Math.round(flightEquivalence).toLocaleString(),
    cumulativeElectricity: Math.round(cumulativeElectricity).toLocaleString(),
    personEquivalence: Math.round(personEquivalence).toLocaleString(),
    cumulativeSmartphone: Math.round(cumulativeSmartphone).toLocaleString(),
    cumulativeSmartphoneWater: Math.round(cumulativeSmartphoneWater).toLocaleString(),
    cumulativePC: Math.round(cumulativePC).toLocaleString(),
    cumulativePCWater: Math.round(cumulativePCWater).toLocaleString(),
    cumulativeEWaste: Math.round(cumulativeEWaste).toLocaleString(),
    cumulativeEWasteNonRecycled: Math.round(cumulativeEWasteNonRecycled).toLocaleString(),
    cumulativeCopper: Math.round(cumulativeCopper).toLocaleString(),
    cumulativeCopperOre: Math.round(cumulativeCopperOre).toLocaleString(),
    cumulativeElectricityBitcoin: Math.round(cumulativeElectricityBitcoin).toLocaleString(),
    visaEquivalence: visaEquivalence.toFixed(1),
    cumulativeChatGPTRequest: Math.round(cumulativeChatGPTRequest).toLocaleString(),
    cumulativeChatGPTElectricity: Math.round(cumulativeChatGPTElectricity).toLocaleString(),
    googleEquivalence: Math.round(googleEquivalence).toLocaleString(),
    cumulativeAmazon: Math.round(cumulativeAmazon).toLocaleString(),
    cumulativeShein: Math.round(cumulativeShein).toLocaleString(),
    cumulativeNewServer: Math.round(cumulativeNewServer).toLocaleString(),
    totalServer: Math.round(totalServer).toLocaleString()
  };
}

var spanYear = document.getElementById("year");
var stat1 = document.getElementById("stat1");
var stat2 = document.getElementById("stat2");
var stat3 = document.getElementById("stat3");
var stat4 = document.getElementById("stat4");
var stat5 = document.getElementById("stat5");
var stat6 = document.getElementById("stat6");
var stat7 = document.getElementById("stat7");
var stat8 = document.getElementById("stat8");
var stat9 = document.getElementById("stat9");
var stat10 = document.getElementById("stat10");

if (spanYear) spanYear.innerHTML = YEAR;

function getRandomDelay(delayed) {
  return delayed ? Math.random() * 1000 : 0;
}

function updateDisplay(delayed) {
  if (!stat1) return;
  var ms = getMillisecondsSinceNewYear();
  var m = calculateCumulativeMetrics(ms);
  setTimeout(function() { stat1.innerHTML = "CO2 Emissions: " + m.cumulativeCO2 + " tons<br>Equivalent to " + m.flightEquivalence + " Paris-NY flight tickets"; }, getRandomDelay(delayed));
  setTimeout(function() { stat2.innerHTML = "Electricity Consumption: " + m.cumulativeElectricity + " kWh<br>Equivalent to the annual consumption of " + m.personEquivalence + " french people"; }, getRandomDelay(delayed));
  setTimeout(function() { stat3.innerHTML = "E-Waste produced: " + m.cumulativeEWaste + " tons<br>Including " + m.cumulativeEWasteNonRecycled + " tons not recycled (" + Math.round((1 - E_WASTE_RECYCLING) * 100) + "%)"; }, getRandomDelay(delayed));
  setTimeout(function() { stat4.innerHTML = "Smartphones Sold: " + m.cumulativeSmartphone + " units<br>Using " + m.cumulativeSmartphoneWater + " liters of water"; }, getRandomDelay(delayed));
  setTimeout(function() { stat5.innerHTML = "Laptops and PCs Sold: " + m.cumulativePC + " units<br>Using " + m.cumulativePCWater + " liters of water"; }, getRandomDelay(delayed));
  setTimeout(function() { stat6.innerHTML = "Ore mined for copper in ICT : " + m.cumulativeCopperOre + " tons<br>Producing " + m.cumulativeCopper + " tons of Copper"; }, getRandomDelay(delayed));
  setTimeout(function() { stat7.innerHTML = "The bitcoin network consumed: " + m.cumulativeElectricityBitcoin + " kWh<br>Equivalent to " + m.visaEquivalence + " times the annual energy use of the Visa network"; }, getRandomDelay(delayed));
  setTimeout(function() { stat8.innerHTML = m.cumulativeChatGPTRequest + " requests were made to ChatGPT<br>Consuming " + m.cumulativeChatGPTElectricity + " kWh<br>The Google requests equivalent would be " + m.googleEquivalence + " kWh"; }, getRandomDelay(delayed));
  setTimeout(function() { stat9.innerHTML = "In the US alone, " + m.cumulativeAmazon + " orders were passed to Amazon<br>In the mean time, " + m.cumulativeShein + " orders were passed to Shein"; }, getRandomDelay(delayed));
  setTimeout(function() { stat10.innerHTML = "This year, " + m.cumulativeNewServer + " new servers were installed in Cloud datacenters<br>On a total of " + m.totalServer + " servers"; }, getRandomDelay(delayed));
}

updateDisplay(false);
setInterval(function() { updateDisplay(true); }, 2000);
})();
