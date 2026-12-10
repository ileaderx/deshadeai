# DeShade AI

Remove shadows and backgrounds from photos, adjust brightness and contrast, and apply
colour filters. The same Expo app runs **in the browser**, on **Android** and on **iOS**.

![DeShade AI in a desktop browser and in a phone browser](docs/screenshot.jpg)

The pictures are processed by a small Python server that runs the lightweight DeShade
networks of the master's thesis *GAN-based image shadow and background removal*
([research code](https://github.com/ileaderx/background_removal)). It needs no GPU.

| | Thesis pix2pix (old server) | DeShade (this server) |
|---|---|---|
| Generator size | 54.4 M parameters | 2.9 M parameters |
| Output | 256 × 256 picture | the photo at its own size (up to 16 MP) |
| Shadow error on ISTD at 640 × 480 (Lab, whole image, lower is better) | 10.44 | 6.78 |
| Runs with | TensorFlow | NumPy and ONNX Runtime on the CPU |

The figures come from the research repository, where both networks were trained with the
same CPU budget; the old server's own checkpoints were not measured. In the tests of this
app, a 640 × 480 photo took about 0.1 s on a 4-core cloud server.

## Run the web app

You need [Node.js](https://nodejs.org) 18 and Python 3.9 or newer.

```bash
npm install
npm run build:web
cd server
pip install -r requirements.txt
python app.py
```

Then open <http://localhost:5000>. The server answers the API and serves the web app
(`dist/`) on the same port.

### With Docker

```bash
docker build -t deshadeai .
docker run -p 5000:5000 deshadeai
```

### While developing the interface

Start the server in one terminal and the Expo development server in another:

```bash
cd server && python app.py
```

```bash
npm run web
```

The page at <http://localhost:8081> reloads on every change and sends the pictures to the
server on port 5000 of the same machine.

## Run the app on a phone

1. Start the server on your computer: `cd server && python app.py` (it listens on the local
   network, port 5000).
2. Tell the app where the server is: put your computer's address in `config.js`, or start
   Expo with it, for example
   `EXPO_PUBLIC_API_URL=http://192.168.1.20:5000 npx expo start`.
3. Scan the QR code with Expo Go. The phone and the computer must be on the same network.

## Server API

Every endpoint takes a `multipart/form-data` upload with the picture in the field `image`
and returns the processed picture. Errors are JSON: `{"error": "..."}`.

| Endpoint | Fields | Returns |
|---|---|---|
| `POST /remove_shadow` | `image` | the photo without its shadows (JPEG) |
| `POST /remove_bg` | `image`, `mode` (`transparent`, `color`, `blur`, `black`), `color` (`#rrggbb`) | the subject on a transparent (PNG) or new background |
| `POST /adjust_image` | `image`, `brightness`, `contrast` (−100 to 100, 0 = unchanged) | the adjusted picture |
| `POST /apply_filter` | `image`, `filter` (`grayscale`, `sepia`, `clarendon`, `valencia`, `xpro`, `lark`, `juno`, `gingham`) | the filtered picture |
| `GET /api/health` | | the models, limits and filter names |

All the `POST` endpoints also accept `format` (`png`, `jpeg` or `webp`). Pictures keep their
size and EXIF orientation, transparent pictures keep their transparency, and the response
headers `X-Processing-Time` (milliseconds) and `X-Image-Size` describe the result.

```bash
curl -F image=@photo.jpg http://localhost:5000/remove_shadow -o no-shadow.jpg
curl -F image=@photo.jpg -F mode=blur -F format=jpeg http://localhost:5000/remove_bg -o portrait.jpg
```

### Settings

| Environment variable | Default | Meaning |
|---|---|---|
| `PORT`, `HOST` | `5000`, `0.0.0.0` | where the server listens |
| `DESHADE_THREADS` | all cores | ONNX Runtime threads per model run |
| `DESHADE_CONCURRENCY` | `1` | model runs at the same time |
| `DESHADE_MAX_UPLOAD_MB` | `20` | largest upload |
| `DESHADE_MAX_PIXELS` | `16000000` | larger pictures are scaled down to this many pixels |
| `DESHADE_CORS_ORIGINS` | `*` | web sites that may call the API from a browser (comma-separated) |
| `DESHADE_WEIGHTS`, `DESHADE_WEB_DIR` | `server/weights`, `dist` | where the models and the web build are |

## Tests

```bash
pip install -r server/requirements-dev.txt
python -m pytest server/tests
```

## Project layout

```
App.js, components/     the Expo app (the same code for the web, Android and iOS)
config.js               the server address used by the app
server/app.py           the Flask server
server/filters.py       brightness, contrast and colour filters
server/deshade/         the inference engine, copied from the research repository
server/weights/         the two ONNX models (12 MB each)
model/server.py         the original Keras server, kept for reference
```

## Models and licence

The models in `server/weights` were trained in
[ileaderx/background_removal](https://github.com/ileaderx/background_removal): shadow
removal on ISTD and background removal on DUTS. Both datasets are distributed by their
authors for non-commercial research, so the models may only be used under the same terms.
