from apify_client import ApifyClient
import os 
from dotenv import load_dotenv
load_dotenv()

apify_client = ApifyClient(os.getenv("APIFY_API_TOKEN"))

# Fetch LinkedIn jobs based on search query and location
def fetch_linkedin_jobs(search_query, location = "india", rows=60):
    run_input = {
        "keywords": search_query,
        "location": location,
        "datePosted": "anyTime",
        "companyIds": [],
        "under10Applicants": False,
        "autoConvertToAiSearch": True,
        "scrapeCompany": True,
        "limitPerSource": rows,
        "splitByLocation": False,
    }
    run = apify_client.actor(os.getenv("LINKEDIN_ACTOR_ID")).call(run_input=run_input)
    jobs = list(apify_client.dataset(run.default_dataset_id).iterate_items())
    return jobs


# Fetch Naukri jobs based on search query and location
def fetch_naukri_jobs(search_query, location = "india", rows=60):
    run_input = {
        "keywords": search_query,
        "location": location,
        "sort": "r",
        "jobAge": "7",
        "limit": rows,
    }
    run = apify_client.actor(os.getenv("NAUKRI_ACTOR_ID")).call(run_input=run_input)
    jobs = list(apify_client.dataset(run.default_dataset_id).iterate_items())
    return jobs
