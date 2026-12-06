# REST request shapes with external IDs

Placeholders only. Replace TSTDRV1234567 with your account id and send the requests with your own authentication (see `netsuite-oauth2-m2m-setup`). Run in sandbox first.

Base: `https://TSTDRV1234567.suitetalk.api.netsuite.com/services/rest/record/v1`

## Create with an external ID
```
POST {base}/customer
Content-Type: application/json

{
  "externalId": "shop-cust-10234",
  "companyName": "Example Co",
  "subsidiary": { "id": "1" }
}
```

## Upsert (creates if no match, updates if one exists)
```
PUT {base}/customer/eid:shop-cust-10234
Content-Type: application/json

{
  "companyName": "Example Co Ltd"
}
```

## Read by external ID
```
GET {base}/customer/eid:shop-cust-10234
```

## Look up an ID that contains a pipe (avoid creating these)
```
GET {base}/purchaseOrder?q=externalId IS "RED|PO|1337"
```

## Batch upsert (async, up to 100 items)
```
PUT {base}/customer
Prefer: respond-async
Content-Type: application/vnd.oracle.resource+json; type=collection

{
  "items": [
    { "externalId": "shop-cust-10234", "companyName": "Example Co Ltd" },
    { "externalId": "shop-cust-10235", "companyName": "Sample Trading" }
  ]
}
```
Response: HTTP 202 with a `location` header for the job. Check each task result, not only the job status. Add `Prefer: batch-processing="parallel"` only for independent records.

## Checks after a run
1. Count records with the prefix before and after. A second run of the same file must not change the count.
2. Spot check three records: external ID, name, key fields.
3. Read the failed tasks and write down the error codes you saw.
