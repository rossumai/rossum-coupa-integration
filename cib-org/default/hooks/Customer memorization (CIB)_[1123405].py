import copy
import json
from collections.abc import Callable
from datetime import datetime
from typing import Any, Self

import requests
from pydantic import BaseModel, Field, model_validator
from txscript import TxScript
from txscript.datapoint import MultivalueDatapointField

FILTER_OPERATORS: dict[str, Callable[[Any, Any], bool]] = {
    "$eq": lambda a, b: a == b,
    "$ne": lambda a, b: a != b,
    "$gt": lambda a, b: (a is not None and b is not None and a > b),
    "$gte": lambda a, b: (a is not None and b is not None and a >= b),
    "$lt": lambda a, b: (a is not None and b is not None and a < b),
    "$lte": lambda a, b: (a is not None and b is not None and a <= b),
    "$in": lambda a, b: (b is not None and hasattr(b, "__contains__") and a in b),
    "$nin": lambda a, b: (b is not None and hasattr(b, "__contains__") and a not in b),
}


class Rule(BaseModel):
    schema_id: str
    operator: str = Field(default="$eq")  # default to equality
    value: Any

    @model_validator(mode="after")
    def validate_operator(self) -> Self:
        if self.operator not in FILTER_OPERATORS:
            raise ValueError(
                f"Unsupported operator for a rule: {self.operator}. Supported operators are: {list(FILTER_OPERATORS.keys())}"
            )
        return self


class DatapointToSave(BaseModel):
    schema_id: str
    is_natural_key: bool = False
    is_primary_key: bool = False
    alias: str | None = None


class Settings(BaseModel):
    datapoints_to_save: list[DatapointToSave]
    collection_name: str
    convert_dates: bool = False
    unwind: str | None = None
    # list of condition groups, each condition group is a list of rules which must be met to skip the record
    skip_record_insert: list[list[Rule]] = Field(default_factory=list)
    annotation_id: int | None = None
    long_timestamp: int = Field(default_factory=lambda: int(datetime.now().timestamp() * 1000))
    skip_automated_annotations: bool = True
    custom_index_name: str = "default_all"

    def set_annotation_id(self, value):
        self.annotation_id = value

    @model_validator(mode="after")
    def check_at_least_one_natural_key(self):
        if not any(dp.is_natural_key for dp in self.datapoints_to_save):
            raise ValueError("At least one DatapointToSave must have is_natural_key=True")
        return self

    @model_validator(mode="after")
    def map_aliases(self) -> Self:
        # preprocess aliases into a dict
        aliases_map = {}
        for datapoint in self.datapoints_to_save:
            if datapoint.alias:
                aliases_map[datapoint.schema_id] = datapoint.alias
        if not aliases_map:
            return self

        # fill the alias values into variables
        for condition_group in self.skip_record_insert:
            for rule in condition_group:
                if aliased_key := aliases_map.get(rule.schema_id):
                    rule.schema_id = aliased_key

        return self


class ValidationError(Exception):
    def __init__(self, message):
        super().__init__(message)


class RossumClient:
    def __init__(self, payload: dict) -> None:
        self.base_url = payload["base_url"]
        self.auth_token = payload["rossum_authorization_token"]
        self.headers = self._build_headers()

    def _build_headers(self) -> dict:
        return {"Authorization": f"Bearer {self.auth_token}"}

    def call(self, method: str, endpoint: str, **kwargs) -> dict:
        if endpoint.startswith("https://"):
            url = endpoint
        else:
            url = f"{self.base_url}/api/v1/{endpoint}"
        response = requests.request(method, url, headers=self.headers, **kwargs)
        response.raise_for_status()
        return response.json()


class MongoClient:
    def __init__(self, rossum) -> None:
        self.rossum = rossum
        self.ds_url = f"{rossum.base_url + '/svc/data-storage/api/v1/'}"

    def insert_many(self, payload):
        return self.rossum.call("POST", f"{self.ds_url}data/insert_many", data=json.dumps(payload))

    def insert_one(self, payload):
        return self.rossum.call("POST", f"{self.ds_url}data/insert_one", data=json.dumps(payload))

    def delete_many(self, payload):
        return self.rossum.call("POST", f"{self.ds_url}data/delete_many", json=payload)

    def delete_one(self, payload):
        return self.rossum.call("POST", f"{self.ds_url}data/delete_one", json=payload)

    def find(self, payload):
        return self.rossum.call("POST", f"{self.ds_url}data/find", data=json.dumps(payload))

    def list_indexes(self, payload):
        return self.rossum.call("POST", f"{self.ds_url}indexes/list", data=json.dumps(payload))

    def create_index(self, payload):
        return self.rossum.call("POST", f"{self.ds_url}indexes/create", data=json.dumps(payload))


def handle_indexes(mongo_client, settings):
    indexes = mongo_client.list_indexes({"collectionName": settings.collection_name, "nameOnly": False})

    if {"$**": 1} not in [i["key"] for i in indexes["result"]]:
        # checking the key and not only the index name, because it can be saved under different name
        new_index = mongo_client.create_index(
            {
                "collectionName": settings.collection_name,
                "indexName": settings.custom_index_name,
                "keys": {"$**": 1},
                "options": {},
            }
        )
        if new_index["code"] == "accept":
            return {"messages": [{"content": "New custom index created", "type": "info"}], "operations": []}
        else:
            return {"messages": [{"content": "Index creation failed", "type": "error"}], "operations": []}
    return {"messages": [{"content": "Custom index was already created, skipping", "type": "info"}], "operations": []}


def rossum_hook_request_handler(payload) -> dict | None:
    if payload["event"] == "invocation" or (
        payload["event"] == "annotation_status"
        and payload["action"] in ("changed",)
        and payload["annotation"]["status"] in ("confirmed", "exported")
    ):
        if not payload.get("rossum_authorization_token"):
            return {
                "messages": [{"content": "No token owner set in hook settings.", "type": "error"}],
                "operations": [],
            }
        settings = Settings(**payload["settings"])
        rossum_client = RossumClient(payload)
        mongo_client = MongoClient(rossum_client)
        if payload["event"] == "invocation":
            return handle_indexes(mongo_client, settings)

        settings.set_annotation_id(payload["annotation"]["id"])

        if settings.skip_automated_annotations and payload["annotation"].get("automated"):
            return {
                "messages": [{"content": "Automated document, skipping.", "type": "info", "id": None}],
                "operations": [],
            }

        # fool the txscript that its dealing with supported event
        content = rossum_client.call("GET", payload["annotation"]["content"], timeout=20)["content"]
        payload["annotation"]["content"] = content
        payload["event"] = "annotation_content"
        t_payload = TxScript.from_payload(payload)
        documents = create_documents_from_annotation(t_payload=t_payload, settings=settings)
        if not documents:
            return t_payload.hook_response()
        process_documents(documents=documents, settings=settings, mongo_client=mongo_client, t_payload=t_payload)

        return t_payload.hook_response()

    # ending silently if event is not matched
    return None


def process_documents(
    documents: list[dict], settings: Settings, mongo_client: MongoClient, t_payload: TxScript
) -> None:

    natural_keys = [dp.alias or dp.schema_id for dp in settings.datapoints_to_save if dp.is_natural_key]
    primary_keys = [dp.alias or dp.schema_id for dp in settings.datapoints_to_save if dp.is_primary_key]

    def same_primary_key(doc1: dict, doc2: dict) -> bool:
        return all(
            get_value(document=doc1, paths=pk.split(".")) == get_value(document=doc2, paths=pk.split("."))
            for pk in primary_keys
        )

    def replace_document(document: dict) -> None:
        filter_query = create_filter_query(document=document, natural_key=natural_keys)
        mongo_client.delete_one({"collectionName": settings.collection_name, "filter": filter_query})
        create_record_in_ds(document=document, t_payload=t_payload, mongo_client=mongo_client, settings=settings)

    for document in documents:
        # No primary keys: replace outright
        if not primary_keys:
            replace_document(document)
            continue

        results = mongo_client.find(
            {
                "collectionName": settings.collection_name,
                "query": create_filter_query(document=document, natural_key=natural_keys),
                "sort": {"created_at": -1},
            }
        )["result"]

        if len(results) == 0:
            create_record_in_ds(document=document, t_payload=t_payload, mongo_client=mongo_client, settings=settings)
            continue

        if len(results) == 1:
            if not same_primary_key(results[0], document):
                replace_document(document)
            continue

        # Multiple existing results
        # Delete all except the newest one
        _ids_to_delete = {res["_id"]["$oid"] for res in results[1:]}

        if not same_primary_key(results[0], document):
            # Newest record should be deleted too because primary key is different
            _ids_to_delete.add(results[0]["_id"]["$oid"])

        if _ids_to_delete:
            oids_to_delete = [{"$oid": oid} for oid in _ids_to_delete]
            mongo_client.delete_many(
                {
                    "collectionName": settings.collection_name,
                    "filter": {"_id": {"$in": list(oids_to_delete)}},
                }
            )

        if len(oids_to_delete) == len(results):
            # If everything got deleted, including the newest one, insert a new doc
            create_record_in_ds(document=document, t_payload=t_payload, mongo_client=mongo_client, settings=settings)


def create_documents_from_annotation(t_payload: TxScript, settings: Settings) -> list:
    # simplify raw annotation payload based datapoints_to_save settings, optionally unwind or remove invalid records as defined by skip_record_insert
    documents = simplify_content_and_unwind(t_payload, settings)

    if documents:
        documents = deduplicate_objects(objects=documents)
    if settings.skip_record_insert:
        documents = remove_documents(simplified_documents=documents, settings=settings)

    return documents


def deduplicate_objects(objects: list) -> list:
    unique_strs = set(json.dumps(obj, sort_keys=True) for obj in objects)
    return [json.loads(jsonstr) for jsonstr in unique_strs]


def remove_documents(simplified_documents: list, settings: Settings) -> list:
    if not settings.skip_record_insert:
        return simplified_documents

    included_documents = []
    for doc in simplified_documents:
        # If ANY condition group matches => skip document (OR logic).
        if any(check_document_condition(condition_group, doc) for condition_group in settings.skip_record_insert):
            continue
        included_documents.append(doc)
    return included_documents


def check_document_condition(condition_group: list[Rule], doc: dict) -> bool:
    """
    Returns True if all rules in the condition group match (AND logic).
    """
    for rule in condition_group:
        doc_value = get_value(doc, rule.schema_id.split("."))
        operator_function = FILTER_OPERATORS.get(rule.operator)
        if not operator_function(doc_value, rule.value):
            return False
    return True


def get_value(document: dict, paths: list) -> Any:
    paths.reverse()
    path = paths.pop()
    if path in document and paths:
        value = get_value(document=document[path], paths=paths)
    elif path in document:
        value = document[path]
    else:
        value = ""
    return value


def simplify_content_and_unwind(t_payload: TxScript, settings: Settings) -> list:
    # all the values need to be cast to primitive types because txscript field overloaded class cannot be easily deep copied ...
    def get_and_cast_value(
        datapoint, schema_definition: dict, settings: Settings, value_type: str = None
    ) -> datetime | str | int:
        value_type = value_type or schema_definition.get("enum_value_type") or schema_definition.get("type")
        if value_type == "date" and not settings.convert_dates:
            value = datapoint.attr.normalized_value
        elif value_type == "date" and settings.convert_dates:
            value = datetime.strptime(datapoint, "%Y-%m-%d")
        elif value_type == "number":
            value = round(datapoint, 5) if datapoint.value else None
        else:
            value = datapoint.value
        return value

    # Helper to create nested dictionaries from a dot-separated key
    def set_nested_value(d: dict, key: str, value: Any):
        keys = key.split(".")
        target = d
        for k in keys[:-1]:
            target = target.setdefault(k, {})
        target[keys[-1]] = value

    base_data = {}
    unwind_key = settings.unwind
    unwound_rows = []

    base_fields_settings = [
        s for s in settings.datapoints_to_save if not (unwind_key and s.schema_id.startswith(unwind_key + "."))
    ]
    unwind_fields_settings = [
        s for s in settings.datapoints_to_save if unwind_key and s.schema_id.startswith(unwind_key + ".")
    ]

    # Process all base fields
    for dp_setting in base_fields_settings:
        try:
            leaf_schema_id = dp_setting.schema_id.split(".")[-1]
            datapoint = getattr(t_payload.field, leaf_schema_id)
        except AttributeError:
            continue

        final_key = dp_setting.alias or dp_setting.schema_id
        if isinstance(datapoint.attr._field, MultivalueDatapointField):
            values = [get_and_cast_value(val, val.attr._field.schema, settings) for val in datapoint.all_values]
            set_nested_value(base_data, final_key, values)
        else:
            value = get_and_cast_value(datapoint, datapoint.attr._field.schema, settings)
            set_nested_value(base_data, final_key, value)

    # If no unwind is needed, return the single base document
    if not unwind_key or not unwind_fields_settings:
        return [base_data] if base_data else []

    # Process the unwind table column by column
    for dp_setting in unwind_fields_settings:
        try:
            leaf_schema_id = dp_setting.schema_id.split(".")[-1]
            column_datapoint = getattr(t_payload.field, leaf_schema_id)
        except AttributeError:
            continue

        if not (
            isinstance(column_datapoint.attr._field, MultivalueDatapointField)
            or column_datapoint.attr._field.__class__.__name__ == "MultivalueDatapointField"  # for tests
        ):
            continue

        final_key = dp_setting.alias or dp_setting.schema_id
        cell_values = column_datapoint.all_values

        for index, cell in enumerate(cell_values):
            while len(unwound_rows) <= index:
                unwound_rows.append({})

            value = get_and_cast_value(cell, cell.attr._field.schema, settings)
            set_nested_value(unwound_rows[index], final_key, value)

    # If the unwind operation produced no rows, fall back to returning only the base data.
    if not unwound_rows:
        return [base_data] if base_data else []

    # Combine the base data with each unwound row
    documents = []
    for row_data in unwound_rows:
        doc = copy.deepcopy(base_data)
        for key, value in row_data.items():
            set_nested_value(doc, key, value)
        documents.append(doc)

    return documents


def create_filter_query(document: dict, natural_key: list[str]) -> dict:
    query = {}
    for key in natural_key:
        query[key] = get_value(document=document, paths=key.split("."))
    return query


def create_record_in_ds(document: dict, t_payload: TxScript, mongo_client: MongoClient, settings: Settings) -> None:
    document["annotation_id"] = settings.annotation_id
    document["created_at"] = {"$date": {"$numberLong": settings.long_timestamp}}
    mongo_client.insert_one({"collectionName": settings.collection_name, "document": document})
    t_payload.show_info(f"Document inserted for annotation {settings.annotation_id}: {document}")
    return


def find_by_schema_id(content: dict, schema_id: str) -> list:
    accumulator = []
    for node in content:
        if node["schema_id"] == schema_id:
            accumulator.append(node)
        elif "children" in node:
            accumulator.extend(find_by_schema_id(node["children"], schema_id))
    return accumulator


def find_by_datapoint_id(content, datapoint_id) -> dict | list | None:
    for node in content:
        if node["id"] == datapoint_id:
            return node
        elif "children" in node:
            result = find_by_datapoint_id(node["children"], datapoint_id)
            if result:
                return result
            else:
                continue
    return None


def get_schema_field_by_id(content: dict | list, schema_id: str) -> dict | list | None:
    if not isinstance(content, list):
        return get_schema_field_by_id([content], schema_id)
    for datapoint in content:
        if "id" in datapoint and datapoint["id"] == schema_id:
            return datapoint
        else:
            if "children" in datapoint:
                datapoint = get_schema_field_by_id(datapoint["children"], schema_id)
                if datapoint is not None:
                    return datapoint
    return None