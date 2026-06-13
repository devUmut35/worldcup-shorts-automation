# Photo assets

Put licensed background photos here. The renderer checks folders in this order:

1. `assets/photos/<language>/<packet-id>/`
2. `assets/photos/<language>/<video-title>/`
3. `assets/photos/shared/<format>/`
4. `assets/photos/shared/`

Supported extensions: `.jpg`, `.jpeg`, `.png`, `.webp`.

Use broadcast footage, player photos, FIFA logos, and match screenshots only if you own the rights. The safer default is CC/public-domain city, stadium, crowd, and pitch photos.

Run this to fetch a small starter set from Wikimedia Commons:

```powershell
py .\scripts\fetch_wikimedia_photos.py
```

Attribution data is written to `assets/photos/ATTRIBUTION.md`.

When a video is rendered, the renderer writes a companion
`*_upload_credits.txt` file next to the `.mp4`. Put that credit text in the
YouTube description. Do not place credits inside the video unless you choose to
change the visual style.
