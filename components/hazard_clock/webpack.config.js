// Bundles the React + D3 component into storm_clock/storm_clock.min.js.
// React, ReactDOM and PropTypes are not bundled: Dash already loads them on the page.
const path = require('path');

module.exports = {
  entry: {main: './src/lib/index.js'},
  output: {
    path: path.resolve(__dirname, 'storm_clock'),
    filename: 'storm_clock.min.js',
    library: {name: 'storm_clock', type: 'window'},
  },
  externals: {
    react: 'React',
    'react-dom': 'ReactDOM',
    'prop-types': 'PropTypes',
  },
  module: {
    rules: [{test: /\.jsx?$/, exclude: /node_modules/, use: 'babel-loader'}],
  },
  devtool: 'source-map',
};
