# Optional Keypoint Draft interoperability

AquaTrajectories development research only; this does not add an R runtime dependency, create a release, or certify fish anatomy.

## External tool and scope

[Keypoint Draft](https://github.com/gen21kawa/keypoint-draft), MIT-licensed v0.9.1, commit e1cf2cf0e5926ffb2a15c45ae95759eb334ce46f. Related preprint: Kawakita, [Vision-language models as zero-shot annotators for animal pose estimation](https://arxiv.org/abs/2612.13460). Our adapter uses the pinned Python Project interface and does not copy the GUI, call a vision API, or require GPU access. The upstream Project interface is not a stable public interchange API; pinning is intentional. The offline qualification verifies the actual installed Git commit via pip's direct_url.json.

## Use

Use a separate virtual environment if running locally, not the AquaTrajectories R library:

```sh
python -m pip install numpy==2.2.6 "keypoint-draft @ git+https://github.com/gen21kawa/keypoint-draft.git@e1cf2cf0e5926ffb2a15c45ae95759eb334ce46f"
keypoint-draft
```

Open the preselected **rectified, orientation-normalized** images for one camera in the application and load [fish-template.json](../research/keypoint_draft/fish-template.json). For independent reference work, use manual mode only, do not call the model, and do not view any proposed annotations or reference measurements. Keep one separate project per reviewer and camera, containing the entire preselected frame list. Define landmarks and endpoint species-appropriately before review. Mark invisible anatomy missing, not estimated. The template describes five visible landmarks; the paired validation example measures only snout-to-fork chord.

Create a manifest before opening the annotation project. Use actual image SHA-256 values, source header timestamps in integer nanoseconds, session/specimen/frame identities and rectified image dimensions. The manifest is not a substitute for verified camera synchronization or calibrated coordinates. See the synthetic evidence artifact for a complete example; the following is an illustrative schema, not actual research data:

```json
{
  "schema_version": 1,
  "evidence_scope": "prospective_reviewed_data",
  "reviewer_id": "reviewer-A",
  "review_mode": "manual_reference",
  "blinded_to_reference_and_prediction": true,
  "coordinate_system": "rectified_pixel_centers",
  "calibration_sha256": "<actual SHA-256 of calibration JSON>",
  "frames": [
    {
      "image": "frame-0001.png",
      "image_sha256": "<actual SHA-256 of source image>",
      "session_id": "recording-A",
      "specimen_id": "specimen-A",
      "frame_id": "frame-0001",
      "camera": "left",
      "time_ns": 1234567890,
      "width": 1024,
      "height": 768
    }
  ]
}
```

The blinding flag is a reviewer declaration; do not set it to true if it is not true. AI-assisted projects may be imported for exploratory use but cannot enter the independent-reference assembly. Close the editor and back up the project before running the importer: opening upstream Project can refresh the existing database index, so the importer is not a strictly read-only database operation.

```sh
python research/keypoint_draft/import_review.py path/to/images manifest.json review-output
```

The output is review.json plus landmarks.csv. Every planned frame and landmark remains in the ledger, including unreviewed and invisible points; usable pixel coordinates are null unless both reviewed and visible. Original draft coordinates are separate. The importer validates image hashes, dimensions, project state and source identity, and records the upstream version. A reviewed flag does not authenticate independence. AI-assisted confidence is not calibrated uncertainty.

## Paired independent-reference audit

Supply four review.json snapshots (reviewer A left/right and reviewer B left/right), the exact common calibration JSON, and a reference manifest. Calibration JSON contains P (two 3 x 4 rectified metric projection matrices), width, height, coordinate_system=rectified_pixel_centers, projection_units=m. The reference manifest must declare evidence_scope, endpoint=straight_snout_to_fork_chord, reference_type=independent_manual_chord or expert_stereo_chord, frozen_before_reference_review, and specimens with specimen_id and a reference object containing endpoint, type, units=mm, positive value and source_sha256. Calibration hash is the SHA-256 of the file itself.

```sh
python research/keypoint_draft/assemble_fork.py calibration.json reference.json audit-output A-left/review.json A-right/review.json B-left/review.json B-right/review.json
```

The assembler checks exact frame plan agreement, source hashes and timestamps, calibration hash, two distinct declared reviewers, and observed-point flags. It uses the pre-existing landmark_audit.py for disparity/ray/reprojection gates, reviewer disagreement, minimum three accepted frame pairs per specimen, and equally weighted specimen error summaries. It does not infer a subject identity from an image filename, infer an invisible anatomical endpoint, authenticate independent review, or equate fork chord with total length. Reference provenance must be assessed outside the code. No verified physical accuracy, biological generalization, or real fish annotation results follow from synthetic qualification.

## Qualification

The hosted test creates four actual upstream local projects on synthetic images, applies manual edits and reviewed flags via the upstream Project interface, imports all planned landmarks, assembles the paired review, and runs the existing specimen-level audit. No provider API keys, paid API calls, fish video, or GPU are used. See [workflow](../.github/workflows/keypoint-draft-interop.yml) and [test](../research/keypoint_draft/test_interop.py). Synthetic reviewer IDs and synthetic references are explicitly labelled as fixtures.

Keep the v0.3.0 feature freeze: this is an optional input adapter rather than a new graphical interface or a claim that a vision-language model accurately measures fish.

### Executed qualification (17 December 2026)

[Hosted run 50165972530](https://github.com/stefanosbalaskas/AquaTrajectories/actions/runs/50165972530) completed successfully at AquaTrajectories source commit `9960ecf607706b66536aa307d2c0193e3a750e73`. The installed Keypoint Draft Git commit was verified as `e1cf2cf0e5926ffb2a15c45ae95759eb334ce46f`.

Four actual upstream projects were created programmatically, each containing four synthetic image frames and five planned landmarks per frame. The adapter retained 80 landmark records in total, with 24 observed landmarks and null usable coordinates for the other 56. Three of four planned stereo pairs passed the existing fork-chord audit; the unreviewed fourth pair abstained. The synthetic known-answer chord was reconstructed as 200 mm, with a deliberately set synthetic reference of 198 mm (2 mm bias/MAE/RMSE for one fixture specimen). These numbers demonstrate data interchange and arithmetic, not physical measurement performance. Four source-hash rejections and nine assembly rejection cases passed. No vision-provider API was invoked.

Artifact ID 17166728172; ZIP SHA-256 `fc78e36f5cdc27bb2095e247eb14b21e29c0264e3530377bbce362557bcb76eb`. The downloaded archive was independently checksum-verified and its 19 entries checked, including all four CSV ledgers, manifest and review snapshots, calibration and reference fixtures, audit input/output, source commit and requirements. Artifacts may expire; the tests and results are documented here.

This completes the bounded optional interoperability implementation. Real fish annotation performance, reviewer independence, camera synchronization and independently measured biological dimensions remain external validation requirements. No R API or published release was changed.
