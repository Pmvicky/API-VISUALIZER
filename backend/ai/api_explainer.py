import json
from ai.ai_client import client
from models.ai_models import AIAnalysis
def explain_api_call(api_data):

    prompt=f"""you are an experienced API testing and QA engineer.Analyze the following API request and response.

        API Details:
        Method: {api_data.get("method")}
        URL:{api_data.get("url")}
        Status Code:{api_data.get("status")}
        Request Body: {api_data.get("request_body")}
        Response Body: {api_data.get("response_body")}


        Return your analysis as valid JSON using exactly this structure:

        {{
        "purpose": "What the API appears to do",
        "status": "Successful or Failed",
        "status_explanation": "Explanation of the HTTP status",
        "observations": [
            "Facts observed from the API data"
        ],
        "qa_recommendations": [
            "Suggested QA test scenarios"
        ]
            }}

        Rules:
        1. Return only valid JSON. Do not use Markdown or code fences.
        2. Do not invent information.
        3. Separate observations from recommendations.
        4. Mention when information cannot be determined.
        """


    response = client.models.generate_content(model="gemini-3.5-flash-lite",contents=prompt)

    print("Gemini response object: ",response)
    print("Gemini response text:",repr(response.text))

    if not response.text:
        raise ValueError("Gemini returned an empty response")

    result = json.loads(response.text)

    validated_result=AIAnalysis.model_validate(result)



    return validated_result.model_dump()