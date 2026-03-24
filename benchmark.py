import time
import requests

BASE_URL = "http://127.0.0.1:8000"
FASTA_PATH = "gen_3utr_top42_unique.fasta"


def upload_job():
    with open(FASTA_PATH, "rb") as f:
        files = {"file": f}
        response = requests.post(f"{BASE_URL}/jobs/upload", files=files)
        response.raise_for_status()
        return response.json()


def wait_until_done(job_id: int):
    while True:
        response = requests.get(f"{BASE_URL}/jobs/{job_id}")
        response.raise_for_status()
        data = response.json()

        print(
            f"[job {job_id}] status={data['status']} "
            f"progress={data['progress']}% "
            f"completed={data['completed_tasks']} "
            f"failed={data['failed_tasks']}"
        )

        if data["status"] == "completed":
            return data

        time.sleep(1)


def main():
    start = time.time()

    upload_result = upload_job()
    job_id = upload_result["job_id"]
    print(f"Uploaded job_id={job_id}")

    final_status = wait_until_done(job_id)

    end = time.time()
    elapsed = end - start

    print("\n=== Benchmark Result ===")
    print(f"Job ID: {job_id}")
    print(f"Total Tasks: {final_status['total_tasks']}")
    print(f"Completed Tasks: {final_status['completed_tasks']}")
    print(f"Failed Tasks: {final_status['failed_tasks']}")
    print(f"Elapsed Time: {elapsed:.2f} seconds")


if __name__ == "__main__":
    main()