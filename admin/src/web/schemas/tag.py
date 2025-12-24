from marshmallow import Schema, fields

class TagSchema(Schema):
    id = fields.Int()
    name = fields.Str()
    slug = fields.Str()
    created_at = fields.DateTime()
