# Pivotick browser assets

The JS and CSS under `pivotick/` are the unmodified browser builds from [Pivotick 3.1.0](https://github.com/Pivotick/Pivotick/tree/v3.1.0). The script includes its worker. Serving both files here lets an exercise run without a CDN or npm installation. Keep the upstream [MIT licence](pivotick/LICENSE.txt) with the assets.

To verify the files, download [the npm archive](https://registry.npmjs.org/pivotick/-/pivotick-3.1.0.tgz). Its SHA-256 is `f8a2238e1c893c3cce42a841beaa39009738ea5eb61da3d057e1e51572526876`. Compare `package/dist/pivotick.iife.js` and `package/dist/pivotick.css` to the copies here. The licence is `package/LICENSE` with trailing whitespace trimmed.

When upgrading, check the licence, version and archive digest, update the version in the guide and help dialog, and exercise the grouping, filtering, local pivots and exports from the built site.
