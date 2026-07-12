import json
import chromadb

from dotenv import load_dotenv
from langchain_core.tools import tool
from utils.clients import get_client


load_dotenv(".env")
load_dotenv(".secrets")


CHROMA_PATH = "./chroma_db"
INPUT_FILE = "documents/pitchfork/chroma_inputs.jsonl"


client = get_client(
    use_gateway=True
)


def load_chroma_inputs():
    """
    Load embedding records from JSONL file.
    Removes duplicate IDs because Chroma requires unique IDs.
    """

    records = []
    seen_ids = set()

    with open(
        INPUT_FILE,
        "r",
        encoding="utf-8"
    ) as f:

        for line in f:

            item = json.loads(line)

            record_id = item.get("id")

            if not record_id:
                continue

            # Skip duplicate IDs
            if record_id in seen_ids:
                continue

            seen_ids.add(record_id)
            records.append(item)
    return records



def get_collection():

    chroma = chromadb.PersistentClient(
        path=CHROMA_PATH
    )

    return chroma.get_or_create_collection(
        name="pitchfork_reviews"
    )

def initialize_collection():
    collection = get_collection()
    # Don't reload every time the tool runs
    if collection.count() > 0:
        return collection


    records = load_chroma_inputs()
    if len(records) == 0:
        raise ValueError(
            "No embedding records found."
        )


    ids = []
    embeddings = []
    documents = []
    metadatas = []


    for item in records:

        ids.append(
            item["id"]
        )

        embeddings.append(
            item["embedding"]
        )

        documents.append(
            item["text"]
        )

        metadatas.append(
            item.get(
                "metadata",
                {}
            )
        )

    BATCH_SIZE = 5000
    for start in range(
        0,
        len(ids),
        BATCH_SIZE
    ):

        end = start + BATCH_SIZE

        collection.add(
            ids=ids[start:end],
            embeddings=embeddings[start:end],
            documents=documents[start:end],
            metadatas=metadatas[start:end]
        )
    return collection


@tool
def semantic_search(query: str) -> str:
    """
    Search Pitchfork album reviews using semantic similarity.
    Use this when users ask about music reviews, albums,
    artists, genres, themes, or recommendations based on Pitchfork reviews.
    """


    collection = initialize_collection()


    query_embedding = client.embeddings.create(
        model="text-embedding-3-small",
        input=query
    ).data[0].embedding



    results = collection.query(
        query_embeddings=[
            query_embedding
        ],
        n_results=5
    )


    output = []


    for idx, doc in enumerate(
        results["documents"][0]
    ):

        metadata = results["metadatas"][0][idx]


        output.append(
            {
                "album": metadata.get(
                    "album",
                    "Unknown"
                ),
                "artist": metadata.get(
                    "artist",
                    "Unknown"
                ),
                "genre": metadata.get(
                    "genre",
                    "Unknown"
                ),
                "year": metadata.get(
                    "year",
                    "Unknown"
                ),
                "score": metadata.get(
                    "score",
                    None
                ),
                "review": doc
            }
        )


    return json.dumps(
        output,
        indent=2
    )