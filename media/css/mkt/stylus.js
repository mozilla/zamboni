var stylus = require('stylus');
var fs = require('fs');


fs.readFile(process.argv[2], function(err, content) {
    stylus(content).
    .set('paths', [__dirname])
    .render(function(err, css) {
        if (err) throw err;
        console.log(process.argv[2], css);
    });
});

