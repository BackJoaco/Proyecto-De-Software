from marshmallow import Schema, fields
from datetime import timezone

class ReviewSchema(Schema):
    id = fields.Int(required=True)
    site_id = fields.Int(required=True)
    rating = fields.Int(required=True)
    comment = fields.Str(attribute="content", required=True)
    inserted_at = fields.Method("get_inserted_at")
    updated_at = fields.Method("get_updated_at")
    userAlias = fields.Method("get_user_alias")

    def get_inserted_at(self, obj):
        """Formatea created_at como ISO8601 en UTC."""
        dt = obj.created_at
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    def get_updated_at(self, obj):
        """Formatea updated_at como ISO8601 en UTC."""
        dt = obj.updated_at
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    
    def get_user_alias(self, obj):
        return obj.public_user.name if obj.public_user else None
    
class MetaSchema(Schema):
    page = fields.Int(required=True)
    per_page = fields.Int(required=True)
    total = fields.Int(required=True)


class ReviewSiteSchema(Schema):
    id = fields.Int(required=True)
    name = fields.Str(required=True)
    city = fields.Str(allow_none=True)
    province = fields.Str(allow_none=True)


class UserReviewSchema(ReviewSchema):
    status = fields.Str(required=True)
    rejection_reason = fields.Str(allow_none=True)
    site = fields.Nested(ReviewSiteSchema, attribute="site")


class ReviewListSchema(Schema):
    data = fields.List(fields.Nested(ReviewSchema), required=True)
    meta = fields.Nested(MetaSchema, required=True)


class UserReviewListSchema(Schema):
    data = fields.List(fields.Nested(UserReviewSchema), required=True)
    meta = fields.Nested(MetaSchema, required=True)
    
