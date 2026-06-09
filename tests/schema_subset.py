import re


def validate_schema_subset(value, schema, root_schema=None, path="$"):
    root_schema = root_schema or schema
    if "$ref" in schema:
        ref = schema["$ref"]
        self_parts = ref.removeprefix("#/").split("/")
        resolved = root_schema
        for part in self_parts:
            resolved = resolved[part]
        validate_schema_subset(value, resolved, root_schema, path)
        return

    if "oneOf" in schema:
        failures = []
        matches = 0
        for index, option in enumerate(schema["oneOf"]):
            try:
                validate_schema_subset(value, option, root_schema, path)
            except AssertionError as exc:
                failures.append(f"option {index}: {exc}")
            else:
                matches += 1
        if matches == 0:
            raise AssertionError(f"{path} should match one schema in oneOf; {'; '.join(failures)}")
        if matches > 1:
            raise AssertionError(f"{path} should match exactly one schema in oneOf")

    expected_type = schema.get("type")
    if expected_type == "object":
        if not isinstance(value, dict):
            raise AssertionError(f"{path} should be object")
        min_properties = schema.get("minProperties")
        if min_properties is not None and len(value) < int(min_properties):
            raise AssertionError(f"{path} should contain at least {min_properties} propertie(s)")
        for field in schema.get("required", []):
            if field not in value:
                raise AssertionError(f"{path}.{field} is required")
        for field, child_schema in schema.get("properties", {}).items():
            if field in value:
                validate_schema_subset(value[field], child_schema, root_schema, f"{path}.{field}")
        additional = schema.get("additionalProperties", True)
        if additional is False:
            extra_fields = sorted(set(value) - set(schema.get("properties", {})))
            if extra_fields:
                raise AssertionError(f"{path} has unexpected field(s): {', '.join(extra_fields)}")
        elif isinstance(additional, dict):
            known_fields = set(schema.get("properties", {}))
            for field in sorted(set(value) - known_fields):
                validate_schema_subset(value[field], additional, root_schema, f"{path}.{field}")
    elif expected_type == "array":
        if not isinstance(value, list):
            raise AssertionError(f"{path} should be array")
        min_items = schema.get("minItems")
        if min_items is not None and len(value) < int(min_items):
            raise AssertionError(f"{path} should contain at least {min_items} item(s)")
        item_schema = schema.get("items")
        if item_schema:
            for index, item in enumerate(value):
                validate_schema_subset(item, item_schema, root_schema, f"{path}[{index}]")
    elif expected_type == "string":
        if not isinstance(value, str):
            raise AssertionError(f"{path} should be string")
        min_length = schema.get("minLength")
        if min_length is not None and len(value) < int(min_length):
            raise AssertionError(f"{path} should be at least {min_length} character(s)")
    elif expected_type == "integer":
        if not isinstance(value, int) or isinstance(value, bool):
            raise AssertionError(f"{path} should be integer")
    elif expected_type == "number":
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise AssertionError(f"{path} should be number")
    elif expected_type == "boolean":
        if not isinstance(value, bool):
            raise AssertionError(f"{path} should be boolean")

    if "const" in schema and value != schema["const"]:
        raise AssertionError(f"{path} should equal {schema['const']!r}")
    if "enum" in schema and value not in schema["enum"]:
        allowed = ", ".join(repr(item) for item in schema["enum"])
        raise AssertionError(f"{path} should be one of: {allowed}")
    if "pattern" in schema and isinstance(value, str) and not re.search(schema["pattern"], value):
        raise AssertionError(f"{path} should match pattern {schema['pattern']!r}")
    if "minimum" in schema and isinstance(value, (int, float)) and not isinstance(value, bool):
        if value < schema["minimum"]:
            raise AssertionError(f"{path} should be greater than or equal to {schema['minimum']!r}")
    if "maximum" in schema and isinstance(value, (int, float)) and not isinstance(value, bool):
        if value > schema["maximum"]:
            raise AssertionError(f"{path} should be less than or equal to {schema['maximum']!r}")
    if "exclusiveMinimum" in schema and isinstance(value, (int, float)) and not isinstance(value, bool):
        if value <= schema["exclusiveMinimum"]:
            raise AssertionError(f"{path} should be greater than {schema['exclusiveMinimum']!r}")
