from firecrawl import FirecrawlApp
from openai import OpenAI
from dotenv import load_dotenv
import os
import json
import pandas as pd
from datetime import datetime
import requests


def scrape_data(url):

    load_dotenv()
    
   
    #intialize the firecrawlapp with your api key
    app = FirecrawlApp(api_key=os.getenv("firecrawl_api_key"))

    #scrape a sinle URL
    scrapped_data = app.scrape_url(url)

    #check if the markdown key exists in the scrapped data
    if 'markdown' in scrapped_data:
        return scrapped_data['markdown']
    else:
        raise KeyError("The key markdown does not exists in the scrapped data.")
    
    
#next step is to save the data that is scrapped

def save_raw_data(raw_data, timestamp, output_folder='output'):
    #ensure the output folder exists
    os.markedirs(output_folder, exist_ok=True)

    #Save thew raw markdown data with a timestamp in the filename
    raw_output_path = os.path.join(output_folder, f"raw_data_{timestamp}.md")
    with open(raw_output_path, 'w', encoding='utf-8') as file:
        file.write(raw_data)
    print(f"Raw data saved to {raw_output_path}")

#extracting the structured data from the markdown that we have before

def format_data(data, feilds=None):
    load_dotenv()
    #initialize the OpenAI client with your api key
    client = OpenAI(api_key=os.getenv("open_ai_api_key"))

    #Assign defualt fields if not provided
    if feilds is None:
        feilds = ["Address", "Real Estate Agency", "Price", "Beds", "Baths", "Sqft", "Home Type", "Listing Age", "Picture of Home URL", "Listing URL"]

        #Define system message content
        system_message = f"""You are an intelligent text extraction and conversion assistant. Your task is to extract structured information 
                             from the given text into a JSON format. The JSON should contain only the structured data extractes from the text,
                             with no additional commentery, explanation, or extraneous information.
                             You should encounter cases where you cant find the data of the feilds you have to extract or the data will be in a foregin language.
                             Please process the following text and provide the output in pure JSON format with no words before or after the JSON:"""
        #Define user message content
        user_message = f'Extract the following information from the provided text:\nPage content:\n\n{data}\n\nInformation to extract: {feilds}'

        response = client.chat.completions.create(
            model="gpt-3.5-turbo-1102",
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": system_message},
                {"role": "user", "content": user_message}

            ]
        )

        #Check if the response contains the expected data
        if response and response.choices:
            formatted_data = response.choices[0].message.content.strip()
            
            try:
                parsed_json = json.loads(formatted_data)
            except json.JSONDecodeError as e:
                print(f"Error decoding JSON: {e}")
                print(f"formatted data that caused the error: {formatted_data}")
                raise ValueError("The formatted data is not decoded into JSON.")
            return parsed_json
        else:
            raise ValueError("The OpenAI API response did not contain the expected choices data.")
        
def save_formatted_data(formatted_data, timestamp, output_folder='output'):
    #Ensure the output folder exists
    os.makedirs(output_folder, exist_ok=True)
    #Save the formatted data as a JSON file with a timestamp in the filename
    output_path = os.path.join(output_folder, f'sorted_data_{timestamp}.json')

    with open(output_path, 'w', encoding='utf-8') as file:
        json.dump(formatted_data, file, indent=4)
    print(f"Formatted data saved to {output_path}")

    #check if data is a dictionary and contains excatly one key
    if isinstance(formatted_data, dict) and len(formatted_data) == 1:
        key = next(iter(formatted_data)) #get the single key
        formatted_data = formatted_data[key] 

    #convert the following data into pandas data frame
    df = pd.DataFrame(formatted_data)

    if isinstance(formatted_data, dict):
        fromatted_data = [formatted_data]  # Convert single dict to list for DataFrame
    
    df = pd.DataFrame(formatted_data)
    #save the data to an excel file
    excel_output_path = os.path.join(output_folder, f'sorted_data_{timestamp}.xlsx')
    df.to_excel(excel_output_path, index=False)
    print(f"Data saved to Excel file: {excel_output_path}") 

if __name__ == "__main__":
    #URL to scrape
    url = "https://www.zillow.com/salt-lake-city-ut/"
    #url = "https://www.trulia.com/CA/San_Francisco/"
    #url = "https://www.seloger.com/immobilier/achat/immo-lyon-69/"
    #url = "https://www.amazon.com/smartphone/s?k=smartphone&"
    #phone_feilds = ["Brand", "Model", "Storage Capacity", "Camera Resolution", "Screen Size", "RAM", "Processor", "Price"]
    try:
        #generate timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        #scrape the data
        raw_data = scrape_data(url)
        #save the raw data
        save_raw_data(raw_data, timestamp)
        #format the data
        formatted_data = format_data(raw_data)
        #save the formatted data
        save_formatted_data(formatted_data, timestamp)
    
    except Exception as e:
        print(f"An error occurred: {e}")

                  