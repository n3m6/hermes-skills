# JS/npm release probes

Copy-paste commands, all exercised against a real prerelease. Substitute `<pkg>`, `<old>`, `<new>`.

## 1. Registry facts

```bash
npm view <pkg> dist-tags --json                 # latest vs beta/next/alpha
npm view <pkg> versions --json | tail -c 800    # prerelease cadence
npm view <pkg>@beta version peerDependencies --json
npm view <pkg> --json | python3 -c "import sys,json;d=json.load(sys.stdin);print(d['license'], len(d.get('dependencies') or {}))"
curl -s https://api.npmjs.org/downloads/point/last-week/<pkg>
```

`latest` pointing at the old major while `beta` exists means the new major is not shipped yet — say "prerelease", never "the release".

## 2. What actually ships in the tarball

```bash
ls node_modules/<pkg>/docs | wc -l              # docs-in-package claim
node -e "console.log(JSON.stringify(require('<pkg>/package.json').bin))"
node -e "console.log(JSON.stringify(require('<pkg>/package.json').exports,null,1))"
```

The `exports` map tells you which subpaths are real entry points before you trust a "tiny build" claim.

## 3. Bundle size, apples to apples

Dist entry files are usually re-export stubs; gzipping one directly can report ~100 bytes. Bundle a real usage instead.

```bash
mkdir -p ~/.hermes/cache/scratch/size-old ~/.hermes/cache/scratch/size-new
for d in size-old size-new; do (cd ~/.hermes/cache/scratch/$d && npm init -y >/dev/null && npm i <pkg>@<ver> --silent); done
```

`entry.js` — smallest usage that still imports the real runtime:

```js
import { createActor, createMachine } from '<pkg>';
const m = createMachine({ /* minimal */ });
createActor(m).start();
```

```bash
for d in size-old size-new; do
  cp entry.js ~/.hermes/cache/scratch/$d/entry.js
  (cd ~/.hermes/cache/scratch/$d && npx --yes esbuild@0.25.0 entry.js \
     --bundle --minify --format=esm --outfile=bundle.js --log-level=error >/dev/null \
   && echo "$d raw=$(wc -c < bundle.js) gzip=$(gzip -9c bundle.js | wc -c)")
done
```

Repeat with the subpath entry (`<pkg>/fsm` or equivalent) when the release advertises a small build.

## 4. CLI contract probing

```bash
./node_modules/.bin/<cli> --help            # top-level usage only
./node_modules/.bin/<cli> sub --help        # often treated as a file path -> ENOENT
```

When subcommand help doesn't exist, learn the schema from validation errors: empty `{}`, then a near-miss shape. Messages like "must list existing state IDs prefixed with #" document the format in one round-trip.

## 5. Codemod

```bash
cp sample.ts sample2.ts
npx <cli> migrate 'sample.ts' --dry     # lists transforms, shows NO resulting code
npx <cli> migrate sample2.ts            # apply to a copy only
cat sample2.ts                          # inspect the emitted code
node migrated-check.mjs                 # then execute it and compare behavior
```

A dry run reporting `types-to-schemas`, `lower-actions` etc. proves the transforms matched — not that the output behaves the same. Always execute the migrated module.

## 6. Static-analysis / graph completeness

Packages that ship graph or verification tooling often expose a completeness flag. Read it rather than assuming:

```js
const g = toDirectedGraph(machine);
g.analysis?.transitionTargetsComplete;   // false when opaque functions hide edges
g.analysis?.diagnostics?.length;
```

Run it on (a) the new idiomatic authoring style and (b) a purely declarative definition. The gap between the two is the finding.
