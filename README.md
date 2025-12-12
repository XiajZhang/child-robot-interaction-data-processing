# child-robot-interaction-data-processing
This repo includes scripts that processes child-robot interaction data from multiple raw sources (rosbags, webcam, gopro) to organized, cleaned, and clipped dataset.

Here is a list of scripts:
- [x] `unzip_files.sh`: extract from zip files and organize files.
- [x] `cri_study_session_validation`: to validate study sessions with a reference (e.g., observation_sheet) and match the study sessions with different data modalities.
- [ ] process rosbag messages with a defined set of rosmsgs.
- [ ] identify dialogic interaction snippets through ros information, and extract video clips from synced webcam data.


