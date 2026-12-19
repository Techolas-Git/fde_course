"""AWARENESS ONLY (M4.03): what changes in code when a client uses Azure OpenAI or AWS Bedrock.
Not run in class unless the trainer has cloud credits. The pattern is the same as ours:
a client object, a model (or deployment) name, messages in, text + usage out.

What changes:   endpoint (the client's own resource URL / AWS region)
                model name -> Azure "deployment name" / Bedrock "model or inference profile ID"
                login      -> Azure key or Entra ID; AWS IAM role (no API key in code)
"""


def azure_openai(question):
    from openai import OpenAI
    client = OpenAI(
        base_url="https://<client-resource>.openai.azure.com/openai/v1/",   # the CLIENT's resource, e.g. in Central India
        api_key="<from Azure Key Vault, never in code>",
    )
    r = client.responses.create(model="<deployment-name>",                # the name THEY gave the deployment
                                input=question)
    return r.output_text


def aws_bedrock(question):
    import boto3
    brt = boto3.client("bedrock-runtime", region_name="ap-south-1")        # Mumbai; IAM role gives access
    r = brt.converse(
        modelId="<inference-profile-id, e.g. an 'in.' India profile>",     # copy it from the Bedrock console
        messages=[{"role": "user", "content": [{"text": question}]}],
        inferenceConfig={"maxTokens": 300, "temperature": 0.3},
    )
    return r["output"]["message"]["content"][0]["text"], r["usage"]
