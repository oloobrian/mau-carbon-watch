// Newly authored public reproducibility example. This is a small generic study
// rectangle, not a Mau boundary, field plot, or historical research script.
// Paste into the Earth Engine Code Editor using your own authorized account.
var exampleArea = ee.Geometry.Rectangle([36.0, -1.0, 36.02, -0.98], null, false);

var collection = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
  .filterBounds(exampleArea)
  .filterDate('2024-03-01', '2024-04-01')
  .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 60));

print('Scenes before pixel masking', collection.size());

function maskAndScale(image) {
  var scl = image.select('SCL');
  var usable = scl.neq(3).and(scl.neq(8)).and(scl.neq(9))
    .and(scl.neq(10)).and(scl.neq(11));
  return image.updateMask(usable)
    .select(['B2','B4','B5','B6','B7','B8','B11','B12'])
    .divide(10000);
}

// Check that the collection contains scenes before evaluating a composite.
collection.size().evaluate(function(count) {
  if (!count) {
    print('No imagery available for the example period.');
    return;
  }
  var image = collection.map(maskAndScale).median();
  var nir = image.select('B8');
  var red = image.select('B4');
  var blue = image.select('B2');
  var features = image.normalizedDifference(['B8','B4']).rename('NDVI')
    .addBands(image.expression('2.5*(N-R)/(N+6*R-7.5*B+1)', {N:nir,R:red,B:blue}).rename('EVI'))
    .addBands(image.expression('1.5*(N-R)/(N+R+0.5)', {N:nir,R:red}).rename('SAVI'))
    .addBands(image.normalizedDifference(['B8','B11']).rename('NDMI'))
    .addBands(image.normalizedDifference(['B8','B12']).rename('NBR'))
    .addBands(nir.divide(image.select('B5')).subtract(1).rename('CIre'))
    .addBands(image.normalizedDifference(['B7','B6']).rename('RENDVI_application'))
    .addBands(image.normalizedDifference(['B8','B5']).rename('RENDVI_historical_candidate'));
  print('Illustrative predictors (no labels)', features.sample({
    region: exampleArea, scale: 10, numPixels: 10, seed: 17, dropNulls: true
  }));
});
