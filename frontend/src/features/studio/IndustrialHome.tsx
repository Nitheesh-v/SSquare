"use client";

import Link from "next/link";
import { useState } from "react";
import {
  ArrowRight,
  ArrowUpRight,
  Check,
  Focus,
  Layers3,
  Mail,
  MapPin,
  Phone,
  Plus,
  ShieldCheck,
  Truck,
  Wrench,
} from "lucide-react";
import { useReducedMotion } from "@/components/shared/MotionPrimitives";
import { SmartProductImage } from "@/components/shared/SmartProductImage";
import { HeroShowcase } from "@/features/products/HeroShowcase";
import { useQuoteModal } from "@/hooks";
import { COMPANY_INFO } from "@/lib/company-data";
import { STUDIO_MATERIALS } from "./materials";
import { ServiceBlueprint } from "./ServiceBlueprint";
import { useHomeScrollReveals } from "./useHomeScrollReveals";
import "./home-content.css";
import "./service-editorial.css";

const MACHINED_COMPONENTS = "/images/ssquare/machined-components.jpg";
const ALUMINIUM_TOOLING = "/images/ssquare/aluminium-tooling.jpg";

// Match the reference's product order without changing the shared division data.
const HOME_PRODUCTS = [
  { ...STUDIO_MATERIALS[2], photo: ALUMINIUM_TOOLING, illustrative: false },
  { ...STUDIO_MATERIALS[1], photo: MACHINED_COMPONENTS, illustrative: false },
  {
    ...STUDIO_MATERIALS[0],
    photo: STUDIO_MATERIALS[0].image,
    illustrative: true,
  },
];

const CAPABILITIES = [
  "Custom Rubber Components & Molded Products",
  "Steel Fabricated Parts & Structures",
  "Aluminium Profiles, Sheets & Machined Components",
  "Industrial Assemblies & Special-Purpose Parts",
];

const SERVICES = [
  {
    title: "Customization",
    phase: "DEFINE",
    description:
      "Custom rubber, steel and aluminium products made around your drawings or samples, with material, geometry and finish selected for the application.",
    icon: Wrench,
  },
  {
    title: "Quality Assurance",
    phase: "VERIFY",
    description:
      "Technical requirements are reviewed against your approved drawing or sample. Inspection scope and acceptance criteria are agreed during quotation.",
    icon: ShieldCheck,
  },
  {
    title: "Door Delivery",
    phase: "COORDINATE",
    description:
      "Delivery is coordinated through DHL and FedEx. Destination coverage, shipping charges and the project schedule are confirmed in your quotation.",
    icon: Truck,
  },
];

const COMPANY_FACTS = [
  { value: COMPANY_INFO.experienceYears, label: "Years of experience" },
  {
    value: String(STUDIO_MATERIALS.length).padStart(2, "0"),
    label: "Material disciplines",
  },
  {
    value: COMPANY_INFO.address.city,
    label: `Manufacturing base · ${COMPANY_INFO.address.country}`,
  },
];

export function IndustrialHome() {
  const [paused, setPaused] = useState(false);
  const reduced = useReducedMotion();
  const { openQuoteModal } = useQuoteModal();
  const scrollReveals = useHomeScrollReveals({ paused, reduced });

  return (
    <div
      ref={scrollReveals}
      className="studio-home"
      data-testid="industrial-home"
      data-motion-paused={paused || reduced}
    >
      <HeroShowcase paused={paused} onPause={() => setPaused((p) => !p)} />
      <div className="studio-trust-strip">
        <div className="studio-shell">
          <span>
            <Plus size={15} aria-hidden="true" /> CUSTOM BUILT. NEVER OFF THE
            SHELF.
          </span>
          <span>
            <Check size={14} aria-hidden="true" /> Drawing or sample based
          </span>
          <span>
            <Layers3 size={14} aria-hidden="true" /> Three material disciplines
          </span>
          <span>
            <Focus size={14} aria-hidden="true" /> Coimbatore, India
          </span>
        </div>
      </div>

      <section
        id="who-we-are"
        className="studio-section home-about"
        aria-labelledby="about-heading"
      >
        <div className="studio-shell home-editorial-grid">
          <div className="home-editorial-copy" data-scroll-reveal="left">
            <p className="studio-kicker">About Us</p>
            <h2 id="about-heading" className="home-section-heading">
              Who We Are
            </h2>
            <p>
              We are a{" "}
              <strong>
                custom manufacturer and supplier specializing in Rubber, Steel,
                and Aluminium products
              </strong>
              , serving industrial, commercial, and OEM clients. Our
              manufacturing capabilities, combined with technical expertise,
              enable us to deliver <strong>tailor-made solutions</strong> that
              meet complex operational requirements.
            </p>
            <p>
              With {COMPANY_INFO.experienceYears} years of engineering
              experience, our focus is on{" "}
              <strong>
                reliability, precision, and long-term partnerships
              </strong>
              . Based in Coimbatore, we work with you from the first requirement
              to the finished component.
            </p>
            <Link href="/about" className="studio-text-link home-about-link">
              More About Us <ArrowUpRight size={17} aria-hidden="true" />
            </Link>
          </div>
          <figure className="home-editorial-figure" data-scroll-reveal="right">
            <div className="home-editorial-photo">
              <SmartProductImage
                src={MACHINED_COMPONENTS}
                fallbackSrc="/images/division-steel.jpg"
                alt="Machined steel and stainless components from S Square’s published range"
                className="h-full w-full object-cover"
              />
            </div>
            <figcaption>
              <span>PRECISION IN EVERY COMPONENT</span>
              <span>STEEL / STAINLESS</span>
            </figcaption>
          </figure>
        </div>
      </section>

      <section
        id="material-divisions"
        className="studio-section studio-materials home-products"
        aria-labelledby="materials-heading"
      >
        <div className="studio-shell">
          <div className="home-products-intro" data-scroll-reveal="up">
            <p className="studio-kicker">Rubber / Steel / Aluminium</p>
            <h2 id="materials-heading">Explore Our Products</h2>
            <p>
              Three material disciplines. Custom components built around your
              requirement.
            </p>
          </div>
          <div className="studio-material-grid">
            {HOME_PRODUCTS.map((item, i) => (
              <div
                key={item.slug}
                className="studio-material-card"
                data-scroll-reveal={["left", "up", "right"][i]}
                data-reveal-delay={i * 90}
              >
                <Link
                  href={`/products/${item.slug}`}
                  className="studio-material-photo"
                  aria-label={`Explore ${item.division}`}
                >
                  <SmartProductImage
                    src={item.photo}
                    fallbackSrc={item.image}
                    illustrative={item.illustrative}
                    motionPaused={paused}
                    alt={`${item.name} component assortment`}
                    depth
                    className="h-full w-full object-cover"
                  />
                  <span className="photo-code" aria-hidden="true">
                    0{i + 1} / {item.slug.toUpperCase()}
                  </span>
                  <span className="photo-arrow" aria-hidden="true">
                    <ArrowUpRight size={24} />
                  </span>
                </Link>
                <div className="studio-material-content">
                  <h3>{item.division}</h3>
                  <p>{item.summary}</p>
                  <Link
                    className="studio-card-link"
                    href={`/products/${item.slug}`}
                  >
                    View {item.division}
                    <ArrowRight size={17} aria-hidden="true" />
                  </Link>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section
        id="what-we-do"
        className="studio-section home-capabilities"
        aria-labelledby="capabilities-heading"
      >
        <div className="studio-shell home-editorial-grid">
          <div className="home-editorial-copy" data-scroll-reveal="right">
            <p className="studio-kicker">From your drawing to your component</p>
            <h2 id="capabilities-heading" className="home-section-heading">
              What We Do
            </h2>
            <p>
              We design, manufacture, and supply{" "}
              <strong>custom-fabricated components and products</strong>,
              including:
            </p>
            <ul className="home-capability-list">
              {CAPABILITIES.map((capability) => (
                <li key={capability}>
                  <Check size={15} aria-hidden="true" />
                  <span>{capability}</span>
                </li>
              ))}
            </ul>
            <p>
              Every project starts with your application. Material, dimensional,
              finish and inspection requirements are confirmed against your
              drawing or sample, with a focus on{" "}
              <strong>strength, accuracy, and performance</strong>.
            </p>
            <Link href="/about" className="studio-text-link home-about-link">
              More About Us <ArrowUpRight size={17} aria-hidden="true" />
            </Link>
          </div>
          <figure className="home-editorial-figure" data-scroll-reveal="left">
            <div className="home-editorial-photo">
              <SmartProductImage
                src={ALUMINIUM_TOOLING}
                fallbackSrc="/images/division-aluminium.jpg"
                alt="Precision aluminium die-mold tooling from S Square’s published range"
                className="h-full w-full object-cover"
              />
            </div>
            <figcaption>
              <span>BUILT TO DRAWING OR SAMPLE</span>
              <span>ALUMINIUM / TOOLING</span>
            </figcaption>
          </figure>
        </div>
      </section>

      <section
        id="our-services"
        className="studio-section home-services"
        aria-labelledby="services-heading"
        data-design="service-ledger"
      >
        <div className="studio-shell">
          <div className="home-service-topline" aria-hidden="true">
            <span>S SQUARE / ENGINEERING SUPPORT</span>
            <span className="home-service-path">
              <span>SPECIFICATION</span>
              <ArrowRight size={11} />
              <span>COMPONENT</span>
              <ArrowRight size={11} />
              <span>DELIVERY</span>
            </span>
          </div>
          <div className="home-services-intro" data-scroll-reveal="up">
            <div>
              <p className="studio-kicker">Services</p>
              <h2 id="services-heading">Our Services</h2>
            </div>
            <p>
              Practical support at every stage, from your first specification to
              dispatch.
            </p>
          </div>
          <div className="home-services-layout">
            <ServiceBlueprint />
            <ol className="home-service-ledger">
              {SERVICES.map((service, index) => (
                <li
                  key={service.title}
                  className="home-service-row"
                  data-scroll-reveal={index % 2 === 0 ? "right" : "left"}
                  data-reveal-delay={index * 70}
                >
                  <span className="home-service-number" aria-hidden="true">
                    0{index + 1}
                  </span>
                  <div className="home-service-content">
                    <p className="home-service-phase" aria-hidden="true">
                      {service.phase}
                    </p>
                    <h3>{service.title}</h3>
                    <p>{service.description}</p>
                  </div>
                  <span className="home-service-symbol" aria-hidden="true">
                    <service.icon size={24} strokeWidth={1.4} />
                  </span>
                </li>
              ))}
            </ol>
          </div>
        </div>
      </section>

      <section
        className="home-facts"
        aria-label="S Square at a glance"
        data-design="technical-facts"
      >
        <div className="studio-shell">
          <div className="home-facts-heading" data-scroll-reveal="up">
            <span>S SQUARE / AT A GLANCE</span>
            <span aria-hidden="true">PEOPLE. MATERIALS. PLACE.</span>
          </div>
          <dl className="home-facts-grid">
            {COMPANY_FACTS.map((fact, index) => (
              <div
                key={fact.label}
                className={index === 2 ? "home-fact-place" : undefined}
                data-scroll-reveal={index === 1 ? "down" : "up"}
                data-reveal-delay={index * 90}
              >
                <span className="home-fact-index" aria-hidden="true">
                  0{index + 1} /
                </span>
                <dt>{fact.label}</dt>
                <dd>{fact.value}</dd>
              </div>
            ))}
          </dl>
        </div>
      </section>

      <section
        id="quick-service"
        className="home-quick-service"
        aria-labelledby="quick-service-heading"
        data-design="project-desk"
      >
        <div className="studio-shell">
          <div className="home-contact-topline" data-scroll-reveal="up">
            <span>A GOOD PART STARTS WITH A CONVERSATION.</span>
            <Link href="/contact">
              Get in touch <ArrowUpRight size={16} aria-hidden="true" />
            </Link>
          </div>
          <div className="home-contact-layout">
            <div className="home-quick-copy" data-scroll-reveal="left">
              <p className="studio-kicker">Quick Service on Your Needs</p>
              <h2 id="quick-service-heading">
                Call <span>{COMPANY_INFO.hours}</span>
              </h2>
              <p className="home-quick-description">
                Reach out to our team for expert guidance and reliable support
                on custom rubber, steel, and aluminium manufacturing.
              </p>
              <a
                href={`tel:${COMPANY_INFO.phoneRaw}`}
                className="home-quick-phone"
              >
                <span aria-hidden="true">
                  <Phone size={22} />
                </span>
                {COMPANY_INFO.phone}
              </a>
              <div className="home-quick-actions">
                <a
                  href="/contact#quote"
                  className="home-quick-quote"
                  aria-haspopup="dialog"
                  onClick={(event) => {
                    // Preserve native navigation, new-tab shortcuts and the no-JS path.
                    if (
                      event.button !== 0 ||
                      event.metaKey ||
                      event.ctrlKey ||
                      event.shiftKey ||
                      event.altKey
                    )
                      return;
                    event.preventDefault();
                    openQuoteModal({
                      division:
                        "Rubber Products, Steel Products, Aluminium Products",
                    });
                  }}
                >
                  Request a Quote
                  <span aria-hidden="true">
                    <ArrowUpRight size={20} />
                  </span>
                </a>
                <a
                  href={`mailto:${COMPANY_INFO.emails.sales}`}
                  className="home-quick-email"
                >
                  <Mail size={16} aria-hidden="true" />
                  {COMPANY_INFO.emails.sales}
                </a>
              </div>
              <p className="home-quick-location">
                <MapPin size={14} aria-hidden="true" />
                {COMPANY_INFO.address.locality}, {COMPANY_INFO.address.city},{" "}
                {COMPANY_INFO.address.country}
              </p>
            </div>
            <figure
              className="home-contact-materials"
              data-scroll-reveal="right"
              data-reveal-delay={120}
            >
              <div className="home-contact-photo-label" aria-hidden="true">
                <span>THE MATERIAL IS JUST THE BEGINNING.</span>
                <Plus size={15} />
              </div>
              <div className="home-quick-photos">
                <div className="home-contact-metal">
                  <SmartProductImage
                    src={MACHINED_COMPONENTS}
                    fallbackSrc="/images/division-steel.jpg"
                    alt="Custom-machined metal component range"
                    className="h-full w-full object-cover"
                  />
                </div>
                <div className="home-contact-rubber">
                  <SmartProductImage
                    src="/images/division-rubber.jpg"
                    fallbackSrc="/images/division-rubber.jpg"
                    illustrative
                    showPlaceholderBadge={false}
                    alt="Rubber seals, gaskets and molded components"
                    className="h-full w-full object-cover"
                  />
                  <span className="home-contact-rubber-note">
                    RUBBER / ILLUSTRATIVE
                  </span>
                </div>
              </div>
              <figcaption>
                <span>
                  Your drawing.
                  <br />
                  Our starting point.
                </span>
                <span>
                  RUBBER / STEEL
                  <br />
                  ALUMINIUM
                </span>
              </figcaption>
            </figure>
          </div>
        </div>
      </section>
    </div>
  );
}
