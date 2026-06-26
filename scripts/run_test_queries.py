"""Fires a mix of answerable and out-of-scope questions at the running
API so the logs table has realistic data for the /analytics endpoint."""

import time

import requests

API_BASE = "http://localhost:8000"

ANSWERABLE_QUERIES = [
    "What happens if AWS suspends my account?",
    "How much notice does AWS give before discontinuing a service?",
    "What is the late payment interest rate?",
    "Can I assign this agreement to another company?",
    "What governing law applies if my AWS Contracting Party is Amazon Web Services, Inc.?",
    "How long after termination can I retrieve my content?",
    "What is the damages cap under Section 9?",
    "Who owns Your Content under this agreement?",
    "What must I do if an End User violates the agreement?",
    "What is the notice period for adverse changes to a Service Level Agreement?",
    "How does the agreement define 'End User'?",
    "What are my responsibilities for securing my account?",
    "Can AWS disclose my content to a government?",
    "What happens to AWS log-in credentials if I leave the company?",
    "How are disputes resolved if the AWS Contracting Party is in India?",
    "What is the confidentiality period for AWS Confidential Information?",
    "What taxes are excluded from the fees I pay?",
    "Under what conditions can AWS terminate the agreement immediately?",
    "What is the AWS Site?",
    "Can I resell AWS Content?",
]

OUT_OF_SCOPE_QUERIES = [
    "What is the capital of France?",
    "How do I bake a chocolate cake?",
    "What is AWS Lambda's pricing model?",
    "Who is the CEO of Amazon?",
    "What is the weather in Seattle today?",
    "Explain quantum computing in simple terms.",
    "What is the refund policy for Amazon retail orders?",
    "How do I reset my Gmail password?",
    "What programming languages does AWS support?",
    "Tell me a joke.",
]


def run():
    queries = ANSWERABLE_QUERIES + OUT_OF_SCOPE_QUERIES
    print(f"Firing {len(queries)} test queries at {API_BASE}/ask ...\n")
    for q in queries:
        resp = requests.post(f"{API_BASE}/ask", json={"query": q})
        print(f"[{resp.status_code}] {q}")
        time.sleep(0.2)


if __name__ == "__main__":
    run()
