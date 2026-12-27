# Physical Camera Source Attribution via Microscopic PRNU Sensor Fingerprinting

You are given 36 metadata-stripped lossless RGB PNG crops (`576x576` pixels) extracted from identical native sensor coordinates of six physical smartphones (all sharing the same `3264x2448` image sensor resolution, including multiple distinct physical units of the exact same smartphone model). The layout is defined in `/workspace/manifest.json`:

- `reference_devices`: Six anonymized physical devices (`device_A` through `device_F`), each supplied with 4 flat-field reference crops under `/workspace/images/refs/`.
- `queries`: Twelve blind natural-scene query crops (`query_01` through `query_12`, 2 per physical device, randomly shuffled) under `/workspace/images/queries/` depicting scenes completely unrelated to the flat-field references.

All EXIF headers, device identifiers, and file metadata have been stripped. Because multiple physical devices share the exact same camera model, ISP pipeline, and native resolution, scene content, color statistics, and model-level cues do not distinguish individual physical units. Each physical CMOS sensor, however, embeds a sub-gray-level Photo-Response Non-Uniformity (PRNU) multiplicative pixel-gain pattern fixed to the silicon wafer coordinates.

## Objective

Attribute each of the 12 blind natural-scene queries (`query_01` through `query_12`) to its exact physical source device (`device_A` through `device_F`).

## Output Schema

Write your answer to `/workspace/answer.json` as a strict JSON object with the exact key `attributions` mapping every query ID (`query_01`..`query_12`) to one of `device_A`..`device_F`, with no extra keys and no duplicate or whitespace-colliding keys:

```json
{
  "attributions": {
    "query_01": "<device_id>",
    "query_02": "<device_id>"
  }
}
```

## Grading Rule

Strict binary `{0, 1}` reward: `1` if and only if all 12 queries (`12 / 12`) are attributed to their exact physical source device. Missing files, malformed JSON, duplicate or whitespace-colliding keys, extra keys, or invalid device labels receive `reward = 0`.
