# frozen_string_literal: true

require "json"

module Jekyll
  class SiteIndexes < Generator
    safe true
    priority :lowest

    class FilterRunner
      include Liquid::StandardFilters
      include Jekyll::Filters

      def initialize(site)
        @context = Liquid::Context.new({}, {}, { :site => site, :page => {} })
      end
    end

    TIMO_GRADE_INCLUDE = "{% include sidebar-timo-grade.html grade=grade in_grade=false %}"
    HKIMO_GRADE_INCLUDE = "{% include sidebar-hkimo-grade.html grade=grade in_grade=false %}"

    def generate(site)
      f = FilterRunner.new(site)
      posts = site.posts.docs
      langs = Array(site.config["languages"]).map(&:to_s)
      langs |= site.pages.map { |p| p.data["lang"] }.compact.map(&:to_s)
      langs |= posts.map { |d| d.data["lang"] }.compact.map(&:to_s)
      langs.uniq!

      chapter_pages = {}
      lang_posts = {}
      chapter_posts = {}
      by_category = {}
      langs.each do |lang|
        in_lang = f.where(site.pages, "lang", lang)
        chapter_pages[lang] = f.sort(f.where(in_lang, "layout", "page"), "chapter")
        lang_posts[lang] = f.where(posts, "lang", lang)

        groups = {}
        lang_posts[lang].each do |post|
          key = f.append(f.plus(post.to_liquid["chapter"], 0), "")
          (groups[key] ||= []) << post
        end
        chapter_posts[lang] = groups.transform_values { |list| f.sort(f.sort(list, "date"), "order") }

        cats = {}
        lang_posts[lang].each do |post|
          Array(post.data["categories"]).each { |cat| (cats[cat] ||= []) << post }
        end
        by_category[lang] = cats.transform_values { |list| f.sort(f.sort(list, "date"), "order") }
      end

      site.data["chapter_pages_by_lang"] = chapter_pages
      site.data["lang_posts_by_lang"] = lang_posts
      site.data["chapter_posts_by_lang_chapter"] = chapter_posts
      site.data["posts_by_lang_category"] = by_category
      build_contest_indexes(site, "timo_grades", "timo_grades_by_grade", "timo_sidebar", TIMO_GRADE_INCLUDE)
      build_contest_indexes(site, "hkimo_grades", "hkimo_grades_by_grade", "hkimo_sidebar", HKIMO_GRADE_INCLUDE)
      site.data["chapter_sidebar_html"] = build_chapter_sidebar(site, langs)
    end

    private

    def build_contest_indexes(site, data_key, by_grade_key, sidebar_key, include_tpl)
      issues = site.data.dig(data_key, "grades")
      issues = [] unless issues.is_a?(Array)
      by_issue = {}
      issues.each { |issue| by_issue[issue["slug"].to_s] ||= issue }
      site.data[by_grade_key] = by_issue
      blocks = render_contest_sidebar_blocks(site, issues, include_tpl)
      all = +""
      offsets = {}
      blocks.each do |key, html|
        all << "\n"
        offsets[key] = [all.length, html.length]
        all << html
      end
      site.data[sidebar_key] = { "all" => all, "offsets" => offsets } unless blocks.empty?
    end

    def render_contest_sidebar_blocks(site, issues, include_tpl)
      html = {}
      return html if issues.empty?
      template = Liquid::Template.parse(include_tpl)
      registers = { :site => site, :page => { "url" => "", "grade_slug" => nil } }
      issues.each do |issue|
        key = issue["slug"].to_s
        next if html.key?(key)
        html[key] = template.render!({ "grade" => issue, "page" => { "url" => "", "grade_slug" => nil } },
                                     :registers => registers)
      end
      html
    end

    def build_chapter_sidebar(site, langs)
      cache = {}
      langs.each do |lang|
        payload = site.site_payload
        payload["page"] = { "url" => "", "lang" => lang }
        payload["current_lang"] = lang
        payload["chapter_pages"] = site.data["chapter_pages_by_lang"][lang]
        payload["lang_posts"] = site.data["lang_posts_by_lang"][lang]
        payload["page_chapter_key"] = ""
        template = Liquid::Template.parse("{% include sidebar-chapters.html %}")
        cache[lang] = template.render!(payload, :registers => { :site => site, :page => payload["page"] })
      end
      cache
    end
  end

  Hooks.register :site, :post_write do |site|
    map = {}
    (site.pages + site.docs_to_write).each do |item|
      rel = item.respond_to?(:relative_path) ? item.relative_path : item.path
      next unless rel.to_s.end_with?(".md", ".markdown")
      dest = item.destination(site.dest)
      dest = dest[site.dest.length..-1] if dest.start_with?(site.dest)
      map[rel.to_s.sub(%r{\A/}, "")] = dest.sub(%r{\A/}, "")
    end
    dir = site.in_source_dir(site.config["cache_dir"] || ".jekyll-cache")
    FileUtils.mkdir_p(dir)
    File.write(File.join(dir, "source_map.json"), JSON.generate(map))
  end
end
