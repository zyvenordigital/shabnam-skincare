# Shabnam skincare

A concept skincare store with a 3D opening, designed and built by Zyvenor Digital.

**Live site:** https://zyvenordigital.github.io/shabnam-skincare/

- A 3D serum bottle opens as you scroll
- A routine builder for four skin types and five concerns
- 24 products with search, filters and sorting
- A checker for using two products together
- Cash on Delivery checkout that writes the WhatsApp message

## Change it

Products, prices, delivery terms and skin rules are in `products.js`. Page text is in `index.html`. No build step.

Product pictures are made from the 3D models. After changing a product's name, size or colour, run `python3 -m http.server 8105`, then `python3 tools/render.py product-id`.

Products, formulas and prices are invented. For a real shop, replace the ingredients, claims and safety notes with ones confirmed by the brand.

Three.js (MIT). Gabarito and Figtree (SIL Open Font License).
