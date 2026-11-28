const BOLT_ANGLES = [0, 60, 120, 180, 240, 300];

/** Decorative, static geometry study — never a production drawing or a 3D scene. */
export function ServiceBlueprint() {
  return (
    <figure className="home-service-blueprint" data-scroll-reveal="left">
      <div className="service-blueprint-label" aria-hidden="true">
        <span>DETAIL / A</span>
        <span>DRAWING TO COMPONENT</span>
      </div>
      <svg viewBox="0 0 420 400" fill="none" aria-hidden="true">
        <defs>
          <pattern
            id="service-blueprint-hatch"
            width="6"
            height="6"
            patternUnits="userSpaceOnUse"
            patternTransform="rotate(45)"
          >
            <path d="M0 0V6" stroke="currentColor" strokeOpacity=".13" />
          </pattern>
        </defs>
        <g className="service-blueprint-guides" stroke="currentColor">
          <path d="M24 206H396M210 20V376" strokeDasharray="4 7" />
          <circle cx="210" cy="206" r="150" strokeDasharray="2 8" />
          <path d="M46 51H32V65M374 51H388V65M32 347V361H46M374 361H388V347" />
        </g>
        <g stroke="currentColor" strokeWidth="1.3">
          <path
            d="M150 84H270L332 146V266L270 328H150L88 266V146Z"
            fill="url(#service-blueprint-hatch)"
          />
          <path d="M154 96H266L320 150V262L266 316H154L100 262V150Z" />
          <circle cx="210" cy="206" r="98" />
          <circle cx="210" cy="206" r="67" className="service-blueprint-core" />
          <circle cx="210" cy="206" r="57" />
          <circle cx="210" cy="206" r="24" />
          {BOLT_ANGLES.map((angle) => {
            const radians = ((angle - 30) * Math.PI) / 180;
            const x = 210 + Math.cos(radians) * 119;
            const y = 206 + Math.sin(radians) * 119;
            return (
              <g key={angle}>
                <circle cx={x} cy={y} r="8" />
                <path
                  d={`M${x - 12} ${y}h24M${x} ${y - 12}v24`}
                  strokeWidth=".6"
                />
              </g>
            );
          })}
          <path d="M206 206H214M210 202V210M148 81V45H272V81M153 40L143 50M267 40L277 50" />
          <path d="M338 145H365V266H338M360 150L370 140M360 271L370 261" />
          <path d="M251 228L301 278H368" />
          <circle cx="251" cy="228" r="3" fill="currentColor" />
        </g>
        <g className="service-blueprint-type" fill="currentColor">
          <text x="210" y="32" textAnchor="middle">
            YOUR GEOMETRY
          </text>
          <text x="371" y="294" textAnchor="end">
            YOUR SPECIFICATION
          </text>
          <text x="210" y="384" textAnchor="middle">
            CUSTOM BY DESIGN
          </text>
        </g>
      </svg>
      <figcaption>
        <span>ILLUSTRATIVE ENGINEERING STUDY</span>
        <span>NOT A PRODUCTION DRAWING</span>
      </figcaption>
    </figure>
  );
}
