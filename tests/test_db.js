db = db.getSiblingDB('mydb');

// Insert into ExtractorDBResult – valid
db.ExtractorDBResult.insertOne({
  _id: "result_001",
  tax_no: "123456789",
  pages: [
    {
      url: "https://example.com/page1",
      date: new Date("2024-01-01"),
      content: "Page content here..."
    }
  ]
});

// Insert into ExtractorDBResult – invalid (missing "content")
try {
  db.ExtractorDBResult.insertOne({
    _id: "result_002",
    tax_no: "987654321",
    pages: [
      {
        url: "https://example.com/page2",
        date: new Date("2024-01-02")
        // missing "content"
      }
    ]
  });
} catch (e) {
  print("Expected validation error (ExtractorDBResult):", e.message);
}

// Insert into CompanyDBModel – valid
db.CompanyDBModel.insertOne({
  _id: "company_001",
  tax_no: "123456789",
  urls: {
    main: "https://company.com",
    career: "https://company.com/careers",
    news: "https://company.com/news"
  },
  logo: "https://company.com/logo.png",
  name: "Example Corp",
  tags: ["IT", "AI"],
  description_long: "A company description...",
  description_short: "Short desc",
  use_cases: [
    {
      title: "Use Case 1",
      description: "Description of use case.",
      references: [
        {
          url: "https://ref.com",
          company_name: "RefCo"
        }
      ]
    }
  ],
  references: [
    {
      url: "https://ref-main.com",
      company_name: "MainRef"
    }
  ],
  contact: {
    contact_partner: "John Doe",
    street: "Main St",
    no: "42",
    zip: "12345",
    city: "Leipzig",
    phone: "+49 123 4567890",
    email: "contact@example.com",
    coordinates: {
                "lat": 51.3397,
                "lon": 12.3731
    }
  },
  last_update: new Date(),
  key_facts: ["Founded 2020", "100+ employees"]
});

// Insert into CompanyOverviewDBModel – valid
db.CompanyOverviewDBModel.insertOne({
  _id: "overview_001",
  logo: "https://company.com/logo.png",
  name: "Example Corp",
  description: "Innovative tech company.",
  location: {
    street: "Main St",
    no: "42",
    zip: "12345",
    city: "Leipzig",
    coordinates: {
            "lat": 51.3397,
            "lon": 12.3731
    }
  },
  tags: ["AI", "Automation"]
});

// Insert into CompanyOverviewDBModel – invalid (missing "tags")
try {
  db.CompanyOverviewDBModel.insertOne({
    _id: "overview_002",
    logo: "https://company.com/logo2.png",
    name: "Another Corp",
    description: "Another company.",
    location: {
      street: "Second St",
      no: "99",
      zip: "54321",
      city: "Berlin",
      coordinates: {
            "lat": 51.3397,
            "lon": 12.3731
      }
    }
    // missing tags
  });
} catch (e) {
  print("Expected validation error (CompanyOverviewDBModel):", e.message);
}
