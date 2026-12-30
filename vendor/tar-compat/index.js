'use strict';
// tar >= 8 removed the stream/callback API: extract() returns a Promise and
// takes `file`/`input`, create() is promise-only. @mapbox/node-pre-gyp@1.0.9
// and @tensorflow/tfjs-node@4.22.0 still pipe into tar.extract()/tar.x()
// during their install scripts, which run before any postinstall patch could
// apply, so the compatibility layer has to be the `tar` package itself
// (wired in via the root package.json overrides).
const { Writable } = require('stream');
const real = require('tar-8');

function extract(opts, paths) {
  if (opts && (opts.file || opts.input)) {
    return real.extract(opts, paths);
  }
  // Legacy stream mode: caller pipes a tarball into the returned Writable.
  const chunks = [];
  return new Writable({
    write(chunk, encoding, callback) {
      chunks.push(chunk);
      callback();
    },
    final(callback) {
      real
        .extract({ ...opts, input: Buffer.concat(chunks) }, paths)
        .then(() => callback(), callback);
    },
  });
}

function create(opts, paths, callback) {
  if (typeof paths === 'function') {
    callback = paths;
    paths = undefined;
  }
  const promise = real.create(opts, paths);
  if (typeof callback === 'function') {
    promise.then(() => callback(), callback);
  }
  return promise;
}

module.exports = { ...real, extract, x: extract, create, c: create };
