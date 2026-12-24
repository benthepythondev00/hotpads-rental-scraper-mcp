# Ready-to-Run Prompts for Hotpads Rental Scraper MCP

1. **Newest Austin 1-2 BR apartment watch**
   "Use `search_hotpads_rentals` to fetch the 10 newest apartments for rent in `austin-tx` between $1,400 and $3,200 with at least 1 bedroom (`sortBy: newest`). List the property name, address, rent range, units available, `listed_at`, and `lead_score`."

2. **Verified multi-unit leasing leads with phone numbers**
   "Call `find_top_hotpads_leads` for `san-francisco-ca` with `minLeadScore: 55`, `verifiedOnly: true`, `requirePhone: true`, and `minUnitsAvailable: 5`. Return a ranked table ready for outreach."

3. **Pet-friendly comps with school ratings**
   "Run `search_hotpads_rentals` for `78758` with `petsAllowed: dogs,cats`, `includeDetails: true`, and `maxListings: 5`. Summarize pet fees (`pet_policy`), move-in dates (`available_date`), and nearby schools."

4. **Direct URL detail enrichment**
   "Call `get_hotpads_listing_details` on `https://hotpads.com/presidium-waterford-austin-tx-78758-25hhzvh/pad` and extract the full amenities list, contact phone, pet policy, and schools."

5. **City market benchmark**
   "Use `summarize_hotpads_market` on `austin-tx` for `apartments-for-rent` and report the median minimum rent, verified listing share, total available units, ZIP code distribution, and top 5 leads."
