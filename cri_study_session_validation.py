"""
This script is used to validate the cid study count from the observation sheet and the rosbags.
The script will:
1. Load the observation sheet and the rosbag directory.
2. Process the rosbags to get the cid sessions.
3. Cross check the cid sessions with the observation sheet.
4. Report the number of participants and the session counts.
5. Record the matched sessions and unmatched sessions.
"""
import os
import sys
import glob
import pandas as pd
import datetime
import numpy as np

def load_observation_sheet(observation_sheet_path):
    school_code = {
        2: "educare",
        3: "ansley",
        4: "ancs",
    }
    observation_df = pd.read_excel(observation_sheet_path, header=0)
    cid = ["c" + str(x)[1:] for x in observation_df["cid"].tolist()]
    observation_df["cid"] = cid
    print(observation_df.columns)
    observation_df["Date"] = observation_df["Date"].apply(lambda x: datetime.datetime.strptime(x, "%m/%d/%Y").strftime("%Y-%m-%d"))
    observation_df["School"] = observation_df["School"].apply(lambda x: school_code[x])
    observation_df["cid_date"] = observation_df["cid"] + "-" + observation_df["Date"]
    return observation_df

def load_all_rosbag_names_by_site(site_map, rosbag_dir):
    all_rosbag_names = dict()
    for site in site_map.keys():
        all_rosbag_names[site] = []

        for station in site_map[site]:
            if not os.path.exists(os.path.join(rosbag_dir, station)):
                continue
            grabbed_rosbag_names = [os.path.basename(x) for x in glob.glob(os.path.join(rosbag_dir, station, "*.bag*"))]
            # print(f"Grabbed rosbag names: {grabbed_rosbag_names}")
            all_rosbag_names[site].extend(grabbed_rosbag_names)
    return all_rosbag_names


def process_rosbag_name_to_cid_sessions(rosbag_names_by_site):

    all_child_sessions = pd.DataFrame(columns=["site", "child_id", "date", "session_id", "cid_date"])
    for site in rosbag_names_by_site.keys():
        site_child_sessions = dict()
        for rosbag_name in rosbag_names_by_site[site]:
            child_id = rosbag_name.split("_")[0]
            session_uid = rosbag_name.split(".")[0].split("_")[-1]
            date = session_uid[:10]
            if child_id + "-" + date not in site_child_sessions:
                site_child_sessions[child_id + "-" + date] = [site, child_id, date, session_uid, child_id + "-" + date]
            else:
                site_child_sessions[child_id + "-" + date][3] += ";" + session_uid
        site_df = pd.DataFrame(list(site_child_sessions.values()), columns=["site", "child_id", "date", "session_id", "cid_date"])
        site_df.sort_values(by=["child_id", "date"], inplace=True)
        all_child_sessions = pd.concat([all_child_sessions, site_df])
    return all_child_sessions

def record_matched_sessions(shared_sessions, all_child_sessions, ra_observations, output_dir):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    matched_sessions = all_child_sessions[all_child_sessions["cid_date"].isin(shared_sessions)][["cid_date", "site", "session_id"]]
    merged_sessions = ra_observations.merge(matched_sessions, on="cid_date", how="left")
    additional_bags = all_child_sessions[~all_child_sessions["cid_date"].isin(shared_sessions)]
    all_child_sessions.to_csv(os.path.join(output_dir, "all_child_sessions.csv"), index=False)
    merged_sessions.to_csv(os.path.join(output_dir, "merged_observation_sheet.csv"), index=False)
    additional_bags.to_csv(os.path.join(output_dir, "unmatched_rosbags.csv"), index=False)
    return merged_sessions

def cross_check_dates_with_observations(all_child_sessions, ra_observations, output_dir):
    # print(ra_observations.head())
    # print(all_child_sessions.head())
    ra_obs_cid_sessions = set(ra_observations["cid_date"].tolist())
    rosbag_child_sessions = set(all_child_sessions["cid_date"].tolist())
    shared_sessions = ra_obs_cid_sessions.intersection(rosbag_child_sessions)
    missed_rosbags = ra_obs_cid_sessions.difference(rosbag_child_sessions)
    additional_rosbags = rosbag_child_sessions.difference(ra_obs_cid_sessions)
    # print(f"Shared sessions: {shared_sessions}")
    # print(f"Missed rosbags: {missed_rosbags}")
    # print(f"Additional rosbags: {additional_rosbags}")

    merged_sessions_count = record_matched_sessions(shared_sessions, all_child_sessions, ra_observations, output_dir)
    return merged_sessions_count

def report_cid_session_count(merged_sessions):
    no_participants = merged_sessions["cid"].nunique()
    session_counts = merged_sessions.groupby("cid").size().to_list()
    print(f"Number of participants: {no_participants}")
    print(f"Session counts: {np.mean(session_counts)}, {np.std(session_counts)}")

def main(rosbag_dir, observation_sheet_path):
    
    fall_2025_site_map = {
        "educare": ["s02-n00-nuc-175", "s02-n00-nuc-176", "s02-n00-nuc-177"], 
        "ansley": ["s02-n00-nuc-171", "s02-n00-nuc-173"],
        "ancs": ["s02-n00-nuc-170", "s02-n00-nuc-180"],
    }
    output_dir = os.path.join("./", "validation_output")

    rosbag_by_site = load_all_rosbag_names_by_site(fall_2025_site_map, rosbag_dir)
    rosbag_child_sessions = process_rosbag_name_to_cid_sessions(rosbag_by_site)
    ra_observations = load_observation_sheet(observation_sheet_path)
    merged_sessions = cross_check_dates_with_observations(rosbag_child_sessions, ra_observations, output_dir)

    report_cid_session_count(merged_sessions)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python cri_study_session_validation.py <rosbag_dir> <observation_sheet_path>")
        sys.exit(1)
    rosbag_dir = sys.argv[1]
    observation_sheet_path = sys.argv[2]
    main(rosbag_dir, observation_sheet_path)
