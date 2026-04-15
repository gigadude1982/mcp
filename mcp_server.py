from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.prompts import base
from pydantic import Field  # MCP SDK

mcp = FastMCP("DocumentMCP", log_level="ERROR")


docs = {
    "deposition.md": "This deposition covers the testimony of Angela Smith, P.E.",
    "report.pdf": "The report details the state of a 20m condenser tower.",
    "financials.docx": "These financials outline the project's budget and expenditures.",
    "outlook.pdf": "This document presents the projected future performance of the system.",
    "plan.md": "The plan outlines the steps for the project's implementation.",
    "spec.txt": "These specifications define the technical requirements for the equipment.",
}


@mcp.tool(
    name="read_doc_contents",
    description="Read the contents of a document and return it as a string.",
)
def read_document(
    doc_id: str = Field(
        description="The ID of the document to read.", example="deposition.md"
    ),
):
    if doc_id not in docs:
        raise ValueError(f"Document with ID '{doc_id}' not found.")
    return docs[doc_id]


@mcp.tool(
    name="edit_doc_contents",
    description="Edit the contents of a document and return the updated content as a string.",
)
def edit_document(
    doc_id: str = Field(
        description="The ID of the document to edit.", example="deposition.md"
    ),
    old_content: str = Field(
        description="The old content of the document to replace.  Must match exactly.",
        example="This deposition covers the testimony of Angela Smith, P.E.",
    ),
    new_content: str = Field(
        description="The new content for the document.", example="Updated content here."
    ),
):
    if doc_id not in docs:
        raise ValueError(f"Document with ID '{doc_id}' not found.")
    if old_content not in docs[doc_id]:
        raise ValueError("Old content not found in current content of the document.")

    docs[doc_id] = docs[doc_id].replace(old_content, new_content)
    # return docs[doc_id]


@mcp.resource(
    uri="docs://documents",
    mime_type="application/json",
    description="Return a list of all document IDs available in the system.",
)
def list_docs_ids() -> list[str]:
    return list(docs.keys())


@mcp.resource(
    uri="docs://documents/{doc_id}",
    mime_type="text/plain",
    description="Return the contents of a particular document given its ID.",
)
def get_doc_content(doc_id: str) -> str:
    if doc_id not in docs:
        raise ValueError(f"Document with ID '{doc_id}' not found.")
    return docs[doc_id]


# NOTE: how does claude know to reference the docs array for prompts?
# is it inferred dynamically from the source code or based on the uri protocol?
# e.g. docs://documents/{doc_id}
# we explicitly instruct Claude to use the 'edit_document' tool in the prompt
# to edit the document, but how does it know what tool to use to read the document?
@mcp.prompt(
    name="format",
    description="Rewrite the contents of a document in markdown format.",
)
def format_document(
    doc_id: str = Field(
        description="The ID of the document to format.", example="deposition.md"
    )
) -> list[base.Message]:
    if doc_id not in docs:
        raise ValueError(f"Document with ID '{doc_id}' not found.")
    prompt = f"""
    Your goal is to reformat a document to be written with markdown syntax.

    The id of the document you need to reformat is:

    {doc_id}

    Add in headers, bullet points, tables, etc as necessary. Feel free to add in extra formatting.
    Use the 'edit_document' tool to edit the document. After the document has been reformatted...
    """

    return [base.UserMessage(prompt)]


# TODO: Write a prompt to summarize a doc
if __name__ == "__main__":
    mcp.run(transport="stdio")
