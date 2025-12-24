from marshmallow import Schema, fields
from datetime import timezone

class SiteImageSchema(Schema):
    id = fields.Int(required=True)
    url = fields.Method("get_url")
    is_cover = fields.Bool()
    title_alt = fields.Str()
    description = fields.Str(allow_none=True)
    sort_order = fields.Int()

    def get_url(self, obj):
        return getattr(obj, "public_url", None)


class SiteSchema(Schema):
    id = fields.Int(required=True)
    name = fields.Str(required=True)
    short_description = fields.Str()
    description = fields.Str(attribute="full_description")
    city = fields.Str()
    province = fields.Str()
    country = fields.Str(dump_default="AR")
    lat = fields.Float(attribute="latitude")
    long = fields.Float(attribute="longitude")
    tags = fields.Method("get_tags")
    state_of_conservation = fields.Str(attribute="conservation_state.name")
    inserted_at = fields.Method("get_inserted_at")
    updated_at = fields.Method("get_updated_at")
    images = fields.List(fields.Nested(SiteImageSchema))
    average_rating = fields.Float()
    reviews_count = fields.Int()
    favorite_count = fields.Int()

    def get_tags(self, obj):
        return [tag.name for tag in obj.tags]

    def get_inserted_at(self, obj):
        site_histories = obj.site_histories
        if site_histories:
            dt = min(site_histories, key=lambda sh: sh.changed_at).changed_at
        else:
            return obj.registration_date.strftime("%Y-%m-%d")
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.strftime("%Y-%m-%dT%H:%M:%SZ")

    def get_updated_at(self, obj):
        site_histories = obj.site_histories
        if site_histories:
            dt = max(site_histories, key=lambda sh: sh.changed_at).changed_at
        else:
            return obj.registration_date.strftime("%Y-%m-%d")
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


class MetaSchema(Schema):
    page = fields.Int(required=True)
    per_page = fields.Int(required=True)
    total = fields.Int(required=True)


class SiteListSchema(Schema):
    data = fields.List(fields.Nested(SiteSchema))
    meta = fields.Nested(MetaSchema)
