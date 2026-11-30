import scrapy

class MysterySpider(scrapy.Spider):
    name = 'mystery'
    start_urls = ['https://books.toscrape.com/catalogue/category/books/mystery_3/index.html']

    def parse(self, response):
        # Loop through every book's article container
        for book in response.css('article.product_pod'):
            # Extract the rating word (e.g. "Four" from class="star-rating Four")
            rating_class = book.css('p.star-rating::attr(class)').get()
            rating = rating_class.replace('star-rating', '').strip() if rating_class else None

            # Extract relative URL to details page and follow it
            book_url = book.css('h3 a::attr(href)').get()
            if book_url:
                yield response.follow(
                    book_url,
                    callback=self.parse_book,
                    cb_kwargs={'rating': rating}
                )

        # Follow next page pagination if it exists
        next_page = response.css('li.next a::attr(href)').get()
        if next_page is not None:
            yield response.follow(next_page, callback=self.parse)

    def parse_book(self, response, rating):
        # Extract details from book detail page
        title = response.css('div.product_main h1::text').get()
        price = response.css('p.price_color::text').get()

        # Use XPath following-sibling to locate UPC from table header
        upc = response.xpath('//th[text()="UPC"]/following-sibling::td/text()').get()

        # Extract availability text
        availability = response.xpath('//th[text()="Availability"]/following-sibling::td/text()').get()
        if availability:
            availability = availability.strip()

        yield {
            'title': title,
            'price': price,
            'upc': upc,
            'availability': availability,
            'rating': rating
        }
