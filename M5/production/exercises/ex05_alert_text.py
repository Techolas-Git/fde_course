"""Exercise 5 (error handling): an error alert that is USEFUL.

A useful alert answers 4 questions in 4 lines: what failed, where, what it means for the client, what to check first.
TODO: write format_alert(event) for an n8n Error Trigger event (shape below) so the output matches the Exercises doc.
Then build the same thing in n8n: import n8n/workflows/error_workflow.json, set it as the lead workflow's
error workflow, add a Stop and Error node to force a failure, and screenshot the Slack message.
"""
EVENT = {"workflow": {"id": "7", "name": "Lead intake"},
         "execution": {"id": "412", "url": "https://n8n.example.in/workflow/7/executions/412", "lastNodeExecuted": "CRM upsert",
                       "error": {"message": "401 - The OAuth token used to make this call expired."}}}
RUNBOOK = {"CRM upsert": "re-connect the CRM credential in n8n, then re-run held leads (runbook alert 1)"}


def format_alert(event, waiting_leads=0):
    raise NotImplementedError  # TODO


if __name__ == "__main__":
    print(format_alert(EVENT, waiting_leads=7))
