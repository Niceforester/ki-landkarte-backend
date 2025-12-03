db = db.getSiblingDB('mydb');

db.createCollection("ExtractorDBResult", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["_id", "tax_no", "pages"],
      properties: {
        _id: { bsonType: "string" },
        tax_no: { bsonType: "string" },
        pages: {
          bsonType: "array",
          items: {
            bsonType: "object",
            required: ["url", "date", "content"],
            properties: {
              url: { bsonType: "string" },
              date: { bsonType: "date" },
              content: { bsonType: "string" }
            }
          }
        }
      }
    }
  },
validationLevel: "strict",
validationAction: "error",
});

db.createCollection("CompanyDBModel", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["_id", "tax_no", "urls", "logo", "name", "tags", "description_long", "description_short", "use_cases", "references", "contact", "last_update", "key_facts"],
      properties: {
        _id: { bsonType: "string" },
        tax_no: { bsonType: "string" },
        urls: {
          bsonType: "object",
          required: ["main", "career", "news"],
          properties: {
            main: { bsonType: "string" },
            career: { bsonType: "string" },
            news: { bsonType: "string" }
          }
        },
        logo: { bsonType: "string" },
        name: { bsonType: "string" },
        tags: { bsonType: "array", items: { bsonType: "string" } },
        description_long: { bsonType: "string" },
        description_short: { bsonType: "string" },
        use_cases: {
          bsonType: "array",
          items: {
            bsonType: "object",
            required: ["title", "description", "references"],
            properties: {
              title: { bsonType: "string" },
              description: { bsonType: "string" },
              references: {
                bsonType: "array",
                items: {
                  bsonType: "object",
                  required: ["url", "company_name"],
                  properties: {
                    url: { bsonType: "string" },
                    company_name: { bsonType: "string" }
                  }
                }
              }
            }
          }
        },
        references: {
          bsonType: "array",
          items: {
            bsonType: "object",
            required: ["url", "company_name"],
            properties: {
              url: { bsonType: "string" },
              company_name: { bsonType: "string" }
            }
          }
        },
        contact: {
          bsonType: "object",
          required: ["contact_partner", "street", "no", "zip", "city", "phone", "email", "coordinates"],
          properties: {
            contact_partner: { bsonType: "string" },
            street: { bsonType: "string" },
            no: { bsonType: "string" },
            zip: { bsonType: "string" },
            city: { bsonType: "string" },
            phone: { bsonType: "string" },
            email: { bsonType: "string" },
            coordinates: {
              bsonType: "object",
              required: ["lat", "lon"],
              properties: {
                lat: {bsonType: "double"},
                lon: {bsonType: "double"}
              }
            }
          }
        },
        last_update: { bsonType: "date" },
        key_facts: { bsonType: "array", items: { bsonType: "string" } }
      }
    }
  },
validationLevel: "strict",
validationAction: "error",
});

db.createCollection("CompanyOverviewDBModel", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["_id", "logo", "name", "description", "location", "tags"],
      properties: {
        _id: { bsonType: "string" },
        logo: { bsonType: "string" },
        name: { bsonType: "string" },
        description: { bsonType: "string" },
        location: {
          bsonType: "object",
          required: ["street", "no", "zip", "city", "coordinates"],
          properties: {
            street: { bsonType: "string" },
            no: { bsonType: "string" },
            zip: { bsonType: "string" },
            city: { bsonType: "string" },
            coordinates: {
              bsonType: "object",
              required: ["lat", "lon"],
              properties: {
                lat: { bsonType: "double" },
                lon: { bsonType: "double" }
              }
            }
          }
        },
        tags: { bsonType: "array", items: { bsonType: "string" } }
      }
    }
  },
validationLevel: "strict",
validationAction: "error",
});

db.createCollection("CrawlResultDBModel", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["_id", "tld", "pages"],
      properties: {
        _id: { bsonType: "objectId" },
        tld: { bsonType: "string" },
         pages: {
          bsonType: "array",
          items: {
            bsonType: "object",
            required: ["url", "date", "content"],
            properties: {
              url: { bsonType: "string" },
              date: { bsonType: "date" },
              content: { bsonType: "string" }
            }
          }
        }
      }
    }
  },
validationLevel: "strict",
validationAction: "error",
});

db.createCollection("BlacklistDBModel", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["url"],
      properties: {
        url: { bsonType: "string" }
      }
    }
  },
  validationLevel: "strict",
  validationAction: "error",
});