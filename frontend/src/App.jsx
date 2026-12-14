import { useState, useEffect, useMemo } from "react";
import axios from "axios";

import {
  LayoutDashboard,
  Globe2,
  BrainCircuit,
  Package,
  ChartNoAxesCombined,
  Settings,
  Bell,
  Search,
  ArrowUpRight,
  ArrowDownRight,
  Activity,
  Truck,
  ShieldAlert,
  Menu,
  ChevronLeft,
  ChevronRight,
  RefreshCw,
  CheckCircle2,
  AlertTriangle,
  MapPin,
  Database,
} from "lucide-react";

import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  PieChart,
  Pie,
  Cell,
  Legend,
} from "recharts";

import "./App.css";

// --------------------------------------------------
// API CONFIGURATION
// --------------------------------------------------

const API_URL = "http://127.0.0.1:8000";

// --------------------------------------------------
// SHIPMENT ACTIVITY DATA
// Illustrative data only
// --------------------------------------------------

const shipmentData = [
  { day: "Mon", shipments: 4200, delayed: 1800 },
  { day: "Tue", shipments: 5100, delayed: 2200 },
  { day: "Wed", shipments: 4600, delayed: 1900 },
  { day: "Thu", shipments: 6200, delayed: 2900 },
  { day: "Fri", shipments: 5500, delayed: 2400 },
  { day: "Sat", shipments: 7100, delayed: 3200 },
  { day: "Sun", shipments: 6500, delayed: 2800 },
];

// --------------------------------------------------
// INITIAL SHIPMENT FEATURES
// --------------------------------------------------

const initialFeatures = {
  Type: "DEBIT",
  "Days for shipment (scheduled)": 4,
  "Benefit per order": 91.25,
  "Sales per customer": 314.6400146,
  "Category Id": 73,
  "Customer City": "Caguas",
  "Customer Country": "Puerto Rico",
  "Customer Segment": "Consumer",
  "Department Name": "Fitness",
  Market: "Pacific Asia",
  "Order Region": "Southeast Asia",
  "Order State": "Java Occidental",
  "Product Category Id": 73,
  "Product Price": 327.75,
  "Order Item Discount": 13.10999966,
  "Order Item Discount Rate": 0.039999999,
  "Order Item Quantity": 1,
  "Order Item Total": 314.6400146,
  "Order Profit Per Order": 91.25,
  "Shipping Mode": "Standard Class",
};

// --------------------------------------------------
// NUMERIC FEATURES
// --------------------------------------------------

const numericFields = [
  "Days for shipment (scheduled)",
  "Benefit per order",
  "Sales per customer",
  "Category Id",
  "Product Category Id",
  "Product Price",
  "Order Item Discount",
  "Order Item Discount Rate",
  "Order Item Quantity",
  "Order Item Total",
  "Order Profit Per Order",
];

// --------------------------------------------------
// SIDEBAR NAVIGATION
// --------------------------------------------------

const navigationItems = [
  { name: "Overview", icon: LayoutDashboard },
  { name: "Shipments", icon: Package },
  { name: "Regional Intelligence", icon: Globe2 },
  { name: "AI Predictions", icon: BrainCircuit },
  { name: "Analytics", icon: ChartNoAxesCombined },
];

// --------------------------------------------------
// MAIN APPLICATION
// --------------------------------------------------

function App() {
  // Navigation
  const [activePage, setActivePage] = useState("Overview");

  // Prediction states
  const [features, setFeatures] = useState(initialFeatures);
  const [prediction, setPrediction] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // Dashboard statistics
  const [stats, setStats] = useState(null);
  const [statsLoading, setStatsLoading] = useState(true);
  const [statsError, setStatsError] = useState("");

  // Model information
  const [modelInfo, setModelInfo] = useState(null);

  // Shipment records
  const [shipments, setShipments] = useState([]);
  const [shipmentsLoading, setShipmentsLoading] = useState(false);
  const [shipmentError, setShipmentError] = useState("");
  const [shipmentPage, setShipmentPage] = useState(0);
  const [shipmentFilter, setShipmentFilter] = useState("All");
  const [shipmentSearch, setShipmentSearch] = useState("");
  const [totalShipments, setTotalShipments] = useState(0);

  const SHIPMENTS_PER_PAGE = 100;

  // ------------------------------------------------
  // FETCH DASHBOARD STATISTICS
  // ------------------------------------------------

  const fetchStats = async () => {
    setStatsLoading(true);
    setStatsError("");

    try {
      const response = await axios.get(
        `${API_URL}/api/shipment-stats`
      );

      setStats(response.data);
    } catch (err) {
      console.error("Statistics API error:", err);
      setStatsError("Unable to load shipment statistics.");
    } finally {
      setStatsLoading(false);
    }
  };

  useEffect(() => {
    fetchStats();
  }, []);

  // ------------------------------------------------
  // FETCH MODEL INFORMATION
  // ------------------------------------------------

  useEffect(() => {
    axios
      .get(`${API_URL}/api/model-info`)
      .then((response) => {
        setModelInfo(response.data);
      })
      .catch((err) => {
        console.error("Model information error:", err);
      });
  }, []);

  // ------------------------------------------------
  // FETCH SHIPMENTS
  // ------------------------------------------------

  useEffect(() => {
    if (activePage !== "Shipments") return;

    let cancelled = false;

    const fetchShipments = async () => {
      setShipmentsLoading(true);
      setShipmentError("");

      try {
        const response = await axios.get(
          `${API_URL}/api/shipments`,
          {
            params: {
              limit: SHIPMENTS_PER_PAGE,
              offset: shipmentPage * SHIPMENTS_PER_PAGE,
            },
          }
        );

        if (!cancelled) {
          setShipments(response.data.shipments);
          setTotalShipments(response.data.total_shipments);
        }
      } catch (err) {
        if (!cancelled) {
          setShipmentError(
            err.response?.data?.detail ||
              "Unable to load shipment records. Check your backend."
          );
        }
      } finally {
        if (!cancelled) {
          setShipmentsLoading(false);
        }
      }
    };

    fetchShipments();

    return () => {
      cancelled = true;
    };
  }, [activePage, shipmentPage]);

  // ------------------------------------------------
  // UPDATE PREDICTION INPUTS
  // ------------------------------------------------

  const handleFeatureChange = (name, value) => {
    setFeatures((previous) => ({
      ...previous,
      [name]: numericFields.includes(name)
        ? value === ""
          ? ""
          : Number(value)
        : value,
    }));
  };

  // ------------------------------------------------
  // RUN AI PREDICTION
  // ------------------------------------------------

  const handlePrediction = async (event) => {
    event.preventDefault();

    setLoading(true);
    setError("");
    setPrediction(null);

    try {
      const response = await axios.post(
        `${API_URL}/api/predict`,
        {
          features,
        }
      );

      setPrediction(response.data);
    } catch (err) {
      const detail = err.response?.data?.detail;

      setError(
        typeof detail === "string"
          ? detail
          : detail?.message ||
              "Unable to connect to the prediction API. Please check the backend."
      );
    } finally {
      setLoading(false);
    }
  };

  // ------------------------------------------------
  // SHIPMENT SEARCH AND FILTER
  // ------------------------------------------------

  const filteredShipments = useMemo(() => {
    return shipments.filter((shipment) => {
      const search = shipmentSearch.toLowerCase().trim();

      const matchesSearch =
        !search ||
        String(shipment["Order Id"])
          .toLowerCase()
          .includes(search) ||
        String(shipment["Customer City"])
          .toLowerCase()
          .includes(search) ||
        String(shipment["Customer Country"])
          .toLowerCase()
          .includes(search);

      const risk = Number(shipment["Late_delivery_risk"]);

      const matchesFilter =
        shipmentFilter === "All" ||
        (shipmentFilter === "Late" && risk === 1) ||
        (shipmentFilter === "On Time" && risk === 0);

      return matchesSearch && matchesFilter;
    });
  }, [shipments, shipmentSearch, shipmentFilter]);

  // ------------------------------------------------
  // REGIONAL SUMMARY FOR CURRENTLY LOADED RECORDS
  // ------------------------------------------------

  const regionalData = useMemo(() => {
    const regions = {};

    shipments.forEach((shipment) => {
      const region = shipment["Order Region"] || "Unknown";

      if (!regions[region]) {
        regions[region] = {
          region,
          shipments: 0,
          late: 0,
        };
      }

      regions[region].shipments += 1;

      if (Number(shipment["Late_delivery_risk"]) === 1) {
        regions[region].late += 1;
      }
    });

    return Object.values(regions)
      .map((item) => ({
        ...item,
        latePercentage:
          item.shipments > 0
            ? (item.late / item.shipments) * 100
            : 0,
      }))
      .sort((a, b) => b.shipments - a.shipments);
  }, [shipments]);

  // ------------------------------------------------
  // PAGINATION
  // ------------------------------------------------

  const totalPages = Math.ceil(
    totalShipments / SHIPMENTS_PER_PAGE
  );

  const goToPreviousPage = () => {
    setShipmentPage((previous) => Math.max(0, previous - 1));
  };

  const goToNextPage = () => {
    setShipmentPage((previous) =>
      Math.min(totalPages - 1, previous + 1)
    );
  };

  const changePage = (page) => {
    setActivePage(page);
    setShipmentSearch("");
    setShipmentFilter("All");

    if (page === "Shipments") {
      setShipmentPage(0);
    }
  };

  // ------------------------------------------------
  // PREDICTION LAB COMPONENT
  // ------------------------------------------------

  const PredictionLab = () => (
    <section className="panel prediction-lab">
      <div className="panel-heading">
        <div>
          <h3>AI Shipment Prediction Lab</h3>
          <p>
            Enter shipment details to predict delivery risk
            using Random Forest AI.
          </p>
        </div>

        <BrainCircuit className="purple-icon" />
      </div>

      <form onSubmit={handlePrediction}>
        <div className="prediction-fields">
          {Object.entries(features).map(([name, value]) => (
            <div className="prediction-field" key={name}>
              <label>{name}</label>

              <input
                type={
                  numericFields.includes(name)
                    ? "number"
                    : "text"
                }
                step="any"
                value={value}
                required
                onChange={(event) =>
                  handleFeatureChange(name, event.target.value)
                }
              />
            </div>
          ))}
        </div>

        <button
          type="submit"
          className="predict-button"
          disabled={loading}
        >
          <BrainCircuit size={18} />

          {loading
            ? "Analyzing Shipment..."
            : "Run AI Prediction"}
        </button>
      </form>

      {error && (
        <div className="prediction-error">
          {String(error)}
        </div>
      )}

      {prediction && (
        <div className="prediction-result">
          <span className="result-label">
            AI PREDICTION RESULT
          </span>

          <h2
            className={
              prediction.prediction === 1
                ? "high-risk"
                : "low-risk"
            }
          >
            {prediction.result}
          </h2>

          <div className="result-metrics">
            <div>
              <strong>
                {(
                  prediction.late_delivery_probability * 100
                ).toFixed(2)}%
              </strong>

              <span>Late Delivery Probability</span>
            </div>

            <div>
              <strong>
                {prediction.prediction_confidence_percentage}%
              </strong>

              <span>Prediction Confidence</span>
            </div>
          </div>
        </div>
      )}
    </section>
  );

  // ------------------------------------------------
  // OVERVIEW PAGE
  // ------------------------------------------------

  const OverviewPage = () => (
    <>
      <div className="welcome-section">
        <div>
          <p className="eyebrow">
            SUPPLY CHAIN COMMAND CENTER
          </p>

          <h1>Executive Overview</h1>

          <p className="subtitle">
            Monitor your supply chain. Predict disruptions.
            Make smarter decisions.
          </p>
        </div>

        <div className="live-badge">
          <span className="status-dot"></span>
          MODEL READY
        </div>
      </div>

      {/* STATISTICS */}

      <section className="stats-grid">
        <div className="stat-card">
          <div className="stat-top">
            <span>Total Shipments</span>
            <Package />
          </div>

          <h2>
            {statsLoading
              ? "Loading..."
              : stats
                ? stats.total_shipments.toLocaleString("en-IN")
                : "--"}
          </h2>

          <p className="stat-note">
            Actual dataset shipment records
          </p>
        </div>

        <div className="stat-card">
          <div className="stat-top">
            <span>Late Delivery Risk</span>
            <ShieldAlert />
          </div>

          <h2>
            {statsLoading
              ? "Loading..."
              : stats
                ? `${stats.late_delivery_percentage}%`
                : "--"}
          </h2>

          <p className="stat-note warning">
            Late shipment records
          </p>
        </div>

        <div className="stat-card">
          <div className="stat-top">
            <span>Late Shipments</span>
            <AlertTriangle />
          </div>

          <h2>
            {stats
              ? stats.late_shipments.toLocaleString("en-IN")
              : "--"}
          </h2>

          <p className="stat-note warning">
            Dataset late-delivery records
          </p>
        </div>

        <div className="stat-card">
          <div className="stat-top">
            <span>On-Time Shipments</span>
            <CheckCircle2 />
          </div>

          <h2>
            {stats
              ? stats.on_time_shipments.toLocaleString("en-IN")
              : "--"}
          </h2>

          <p className="stat-note">
            Dataset on-time records
          </p>
        </div>
      </section>

      {statsError && (
        <div className="prediction-error">
          {statsError}
        </div>
      )}

      {/* ANALYTICS */}

      <section className="analytics-grid">
        <div className="panel chart-panel">
          <div className="panel-heading">
            <div>
              <h3>Shipment Activity</h3>
              <p>Illustrative weekly shipment trend</p>
            </div>

            <span className="panel-tag">
              SAMPLE VIEW
            </span>
          </div>

          <div className="chart-area">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={shipmentData}>
                <defs>
                  <linearGradient
                    id="shipmentGradient"
                    x1="0"
                    y1="0"
                    x2="0"
                    y2="1"
                  >
                    <stop
                      offset="0%"
                      stopColor="#38bdf8"
                      stopOpacity={0.3}
                    />

                    <stop
                      offset="100%"
                      stopColor="#38bdf8"
                      stopOpacity={0}
                    />
                  </linearGradient>
                </defs>

                <CartesianGrid
                  stroke="#263448"
                  strokeDasharray="4 4"
                />

                <XAxis
                  dataKey="day"
                  stroke="#8190a5"
                />

                <YAxis stroke="#8190a5" />

                <Tooltip
                  contentStyle={{
                    background: "#111c2e",
                    border: "1px solid #334155",
                    borderRadius: 10,
                  }}
                />

                <Area
                  type="monotone"
                  dataKey="shipments"
                  stroke="#38bdf8"
                  fill="url(#shipmentGradient)"
                  strokeWidth={3}
                />

                <Area
                  type="monotone"
                  dataKey="delayed"
                  stroke="#a78bfa"
                  fill="none"
                  strokeWidth={2}
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>

          <div className="chart-legend">
            <span>
              <i className="blue-dot"></i> Shipments
            </span>

            <span>
              <i className="purple-dot"></i> Delayed
            </span>
          </div>
        </div>

        <div className="panel risk-panel">
          <div className="panel-heading">
            <div>
              <h3>AI Intelligence</h3>
              <p>Supply chain risk insights</p>
            </div>

            <BrainCircuit className="purple-icon" />
          </div>

          <div className="risk-highlight">
            <span>ML MODEL</span>

            <h2>
              {modelInfo?.model || "Random Forest Classifier"}
            </h2>

            <p>
              Analyzes 20 shipment features to predict
              late-delivery risk.
            </p>
          </div>

          <div className="insight-row">
            <div className="insight-icon">
              <Activity />
            </div>

            <div>
              <strong>Risk monitoring</strong>

              <p>
                Identify potentially delayed shipments
                using the AI prediction model.
              </p>
            </div>

            <ArrowUpRight size={18} />
          </div>

          <div className="insight-row">
            <div className="insight-icon purple-bg">
              <BrainCircuit />
            </div>

            <div>
              <strong>Predictive intelligence</strong>

              <p>
                Explore shipment-level risk with the
                prediction lab.
              </p>
            </div>

            <ArrowDownRight size={18} />
          </div>
        </div>
      </section>

      <PredictionLab />

      <section className="bottom-panel panel">
        <div className="bottom-icon">
          <Truck />
        </div>

        <div>
          <h3>Supply Chain Ripple Effect Predictor</h3>

          <p>
            Understand how shipment delays can affect
            connected supply chain operations.
          </p>
        </div>

        <span className="coming-label">
          AI PREDICTION LAB ACTIVE
        </span>
      </section>
    </>
  );

  // ------------------------------------------------
  // SHIPMENTS PAGE
  // ------------------------------------------------

  const ShipmentsPage = () => (
    <>
      <div className="welcome-section">
        <div>
          <p className="eyebrow">SUPPLY CHAIN OPERATIONS</p>

          <h1>Shipment Management</h1>

          <p className="subtitle">
            Explore and monitor actual shipment records
            from the DataCo dataset.
          </p>
        </div>

        <button
          className="refresh-button"
          onClick={() => {
            setShipmentPage(0);
            setShipmentSearch("");
            setShipmentFilter("All");
            setActivePage("Overview");
            setTimeout(() => setActivePage("Shipments"), 0);
          }}
        >
          <RefreshCw size={16} />
          Refresh
        </button>
      </div>

      <section className="stats-grid">
        <div className="stat-card">
          <div className="stat-top">
            <span>Total Records</span>
            <Database />
          </div>

          <h2>
            {totalShipments.toLocaleString("en-IN")}
          </h2>

          <p className="stat-note">Dataset records</p>
        </div>

        <div className="stat-card">
          <div className="stat-top">
            <span>Current Page</span>
            <Package />
          </div>

          <h2>{shipmentPage + 1}</h2>

          <p className="stat-note">
            {SHIPMENTS_PER_PAGE} records per page
          </p>
        </div>

        <div className="stat-card">
          <div className="stat-top">
            <span>Late Shipments</span>
            <ShieldAlert />
          </div>

          <h2>
            {shipments.filter(
              (item) => Number(item.Late_delivery_risk) === 1
            ).length}
          </h2>

          <p className="stat-note warning">
            On the current page
          </p>
        </div>

        <div className="stat-card">
          <div className="stat-top">
            <span>On-Time Shipments</span>
            <CheckCircle2 />
          </div>

          <h2>
            {shipments.filter(
              (item) => Number(item.Late_delivery_risk) === 0
            ).length}
          </h2>

          <p className="stat-note">
            On the current page
          </p>
        </div>
      </section>

      <section className="panel shipments-panel">
        <div className="panel-heading">
          <div>
            <h3>Shipment Records</h3>
            <p>
              Search by order ID, customer city, or country.
            </p>
          </div>

          <Package className="purple-icon" />
        </div>

        <div className="shipment-toolbar">
          <div className="shipment-search">
            <Search size={18} />

            <input
              type="text"
              placeholder="Search order ID, city, country..."
              value={shipmentSearch}
              onChange={(event) =>
                setShipmentSearch(event.target.value)
              }
            />
          </div>

          <select
            value={shipmentFilter}
            onChange={(event) =>
              setShipmentFilter(event.target.value)
            }
            className="shipment-filter"
          >
            <option value="All">All Shipments</option>
            <option value="Late">Late Shipments</option>
            <option value="On Time">On-Time Shipments</option>
          </select>
        </div>

        {shipmentError && (
          <div className="prediction-error">
            {String(shipmentError)}
          </div>
        )}

        {shipmentsLoading ? (
          <div className="shipment-loading">
            <RefreshCw className="spin-icon" />
            Loading shipment records...
          </div>
        ) : (
          <div className="shipment-table-wrapper">
            <table className="shipment-table">
              <thead>
                <tr>
                  <th>Order ID</th>
                  <th>Customer City</th>
                  <th>Country</th>
                  <th>Region</th>
                  <th>Shipping Mode</th>
                  <th>Scheduled Days</th>
                  <th>Delivery Status</th>
                  <th>Risk</th>
                </tr>
              </thead>

              <tbody>
                {filteredShipments.map((shipment, index) => {
                  const isLate =
                    Number(shipment.Late_delivery_risk) === 1;

                  return (
                    <tr key={`${shipment["Order Id"]}-${index}`}>
                      <td>
                        <strong>{shipment["Order Id"]}</strong>
                      </td>

                      <td>{shipment["Customer City"]}</td>

                      <td>{shipment["Customer Country"]}</td>

                      <td>{shipment["Order Region"]}</td>

                      <td>{shipment["Shipping Mode"]}</td>

                      <td>
                        {shipment["Days for shipment (scheduled)"]}
                      </td>

                      <td>
                        {shipment["Delivery Status"]}
                      </td>

                      <td>
                        <span
                          className={
                            isLate
                              ? "shipment-status late"
                              : "shipment-status on-time"
                          }
                        >
                          {isLate ? "Late Risk" : "Low Risk"}
                        </span>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>

            {filteredShipments.length === 0 && (
              <div className="shipment-empty">
                No matching shipment records found.
              </div>
            )}
          </div>
        )}

        <div className="shipment-pagination">
          <span>
            Page {shipmentPage + 1} of {totalPages || 1}
            {" · "}
            {filteredShipments.length} matching records on this page
          </span>

          <div>
            <button
              onClick={goToPreviousPage}
              disabled={shipmentPage === 0 || shipmentsLoading}
            >
              <ChevronLeft size={17} />
              Previous
            </button>

            <button
              onClick={goToNextPage}
              disabled={
                shipmentPage >= totalPages - 1 ||
                shipmentsLoading ||
                totalPages === 0
              }
            >
              Next
              <ChevronRight size={17} />
            </button>
          </div>
        </div>
      </section>
    </>
  );

  // ------------------------------------------------
  // REGIONAL INTELLIGENCE PAGE
  // ------------------------------------------------

  const RegionalPage = () => (
    <>
      <div className="welcome-section">
        <div>
          <p className="eyebrow">GEOGRAPHIC ANALYSIS</p>

          <h1>Regional Intelligence</h1>

          <p className="subtitle">
            Explore shipment distribution and delivery risk
            across the regions in the loaded records.
          </p>
        </div>

        <Globe2 className="purple-icon" size={30} />
      </div>

      <section className="panel">
        <div className="panel-heading">
          <div>
            <h3>Regional Shipment Distribution</h3>

            <p>
              Based on the currently loaded shipment page.
            </p>
          </div>
        </div>

        {shipmentsLoading ? (
          <div className="shipment-loading">
            Loading regional information...
          </div>
        ) : regionalData.length === 0 ? (
          <div className="shipment-empty">
            No regional data available.
          </div>
        ) : (
          <div className="regional-list">
            {regionalData.map((item) => (
              <div className="regional-row" key={item.region}>
                <div className="regional-name">
                  <MapPin size={17} />

                  <strong>{item.region}</strong>
                </div>

                <div className="regional-details">
                  <span>
                    {item.shipments} shipments
                  </span>

                  <span className="regional-risk">
                    {item.latePercentage.toFixed(1)}% late risk
                  </span>
                </div>

                <div className="regional-progress">
                  <div
                    style={{
                      width: `${item.latePercentage}%`,
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
        )}
      </section>
    </>
  );

  // ------------------------------------------------
  // ANALYTICS PAGE
  // ------------------------------------------------

  const AnalyticsPage = () => {
    const pieData = stats
      ? [
          {
            name: "Late Shipments",
            value: stats.late_shipments,
          },
          {
            name: "On-Time Shipments",
            value: stats.on_time_shipments,
          },
        ]
      : [];

    return (
      <>
        <div className="welcome-section">
          <div>
            <p className="eyebrow">DATA & PERFORMANCE</p>

            <h1>Shipment Analytics</h1>

            <p className="subtitle">
              Understand delivery performance using
              actual dataset statistics.
            </p>
          </div>

          <ChartNoAxesCombined
            className="purple-icon"
            size={30}
          />
        </div>

        <section className="stats-grid">
          <div className="stat-card">
            <div className="stat-top">
              <span>Total Shipments</span>
              <Package />
            </div>

            <h2>
              {stats
                ? stats.total_shipments.toLocaleString("en-IN")
                : "--"}
            </h2>
          </div>

          <div className="stat-card">
            <div className="stat-top">
              <span>Late Delivery</span>
              <AlertTriangle />
            </div>

            <h2>
              {stats
                ? `${stats.late_delivery_percentage}%`
                : "--"}
            </h2>
          </div>
        </section>

        <section className="analytics-grid">
          <div className="panel chart-panel">
            <div className="panel-heading">
              <div>
                <h3>Delivery Performance</h3>
                <p>Actual dataset distribution</p>
              </div>
            </div>

            <div className="chart-area">
              {statsLoading ? (
                <div className="shipment-loading">
                  Loading analytics...
                </div>
              ) : (
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={pieData}
                      dataKey="value"
                      nameKey="name"
                      cx="50%"
                      cy="50%"
                      outerRadius={105}
                      label
                    >
                      <Cell fill="#ef6464" />
                      <Cell fill="#22b981" />
                    </Pie>

                    <Tooltip />

                    <Legend />
                  </PieChart>
                </ResponsiveContainer>
              )}
            </div>
          </div>

          <div className="panel risk-panel">
            <div className="panel-heading">
              <div>
                <h3>Model Information</h3>
                <p>Machine learning configuration</p>
              </div>

              <BrainCircuit className="purple-icon" />
            </div>

            <div className="risk-highlight">
              <span>ALGORITHM</span>

              <h2>
                {modelInfo?.model || "Loading model..."}
              </h2>

              <p>
                Machine learning model used for shipment
                delivery risk classification.
              </p>
            </div>

            <div className="insight-row">
              <div className="insight-icon">
                <Database />
              </div>

              <div>
                <strong>Input Features</strong>

                <p>
                  {modelInfo?.features?.length || 0} model
                  features.
                </p>
              </div>
            </div>

            <div className="insight-row">
              <div className="insight-icon purple-bg">
                <Activity />
              </div>

              <div>
                <strong>Output Classes</strong>

                <p>
                  0: No risk · 1: Late delivery risk
                </p>
              </div>
            </div>
          </div>
        </section>
      </>
    );
  };

  // ------------------------------------------------
  // SETTINGS PAGE
  // ------------------------------------------------

  const SettingsPage = () => (
    <>
      <div className="welcome-section">
        <div>
          <p className="eyebrow">PLATFORM CONFIGURATION</p>

          <h1>Settings</h1>

          <p className="subtitle">
            AtmoGraph API and machine learning system information.
          </p>
        </div>

        <Settings className="purple-icon" size={30} />
      </div>

      <section className="panel settings-panel">
        <h3>System Status</h3>

        <div className="settings-row">
          <span>Frontend</span>

          <span className="shipment-status on-time">
            Active
          </span>
        </div>

        <div className="settings-row">
          <span>Backend API</span>

          <span className="shipment-status on-time">
            Connected
          </span>
        </div>

        <div className="settings-row">
          <span>Machine Learning Model</span>

          <span className="shipment-status on-time">
            {modelInfo ? "Loaded" : "Checking"}
          </span>
        </div>

        <div className="settings-row">
          <span>Model Algorithm</span>

          <strong>
            {modelInfo?.model || "Loading..."}
          </strong>
        </div>

        <div className="settings-row">
          <span>Model Input Features</span>

          <strong>
            {modelInfo?.features?.length || "--"}
          </strong>
        </div>

        <div className="settings-row">
          <span>API Address</span>

          <strong>{API_URL}</strong>
        </div>

        <div className="settings-row">
          <span>Application Version</span>

          <strong>AtmoGraph 2.0</strong>
        </div>
      </section>
    </>
  );

  // ------------------------------------------------
  // PAGE TITLE
  // ------------------------------------------------

  const pageTitles = {
    Overview: "Overview",
    Shipments: "Shipments",
    "Regional Intelligence": "Regional Intelligence",
    "AI Predictions": "AI Predictions",
    Analytics: "Analytics",
    Settings: "Settings",
  };

  // ------------------------------------------------
  // MAIN DASHBOARD UI
  // ------------------------------------------------

  return (
    <div className="app-container">
      {/* SIDEBAR */}

      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">
            <Globe2 size={25} />
          </div>

          <div>
            <h2>AtmoGraph</h2>
            <span>INTELLIGENCE PLATFORM</span>
          </div>
        </div>

        <p className="nav-label">WORKSPACE</p>

        <nav>
          {navigationItems.map((item) => {
            const Icon = item.icon;

            return (
              <button
                key={item.name}
                type="button"
                className={`nav-item ${
                  activePage === item.name ? "active" : ""
                }`}
                onClick={() => changePage(item.name)}
              >
                <Icon size={19} />
                {item.name}
              </button>
            );
          })}
        </nav>

        <div className="sidebar-bottom">
          <button
            type="button"
            className={`nav-item ${
              activePage === "Settings" ? "active" : ""
            }`}
            onClick={() => changePage("Settings")}
          >
            <Settings size={19} />
            Settings
          </button>

          <div className="system-status">
            <span className="status-dot"></span>
            All systems operational
          </div>
        </div>
      </aside>

      {/* MAIN CONTENT */}

      <main className="main-content">
        {/* TOPBAR */}

        <header className="topbar">
          <div className="breadcrumb">
            <Menu className="mobile-menu" />

            <span>Workspace</span>

            {" / "}

            <strong>
              {pageTitles[activePage]}
            </strong>
          </div>

          <div className="top-actions">
            <button
              className="icon-button"
              type="button"
              onClick={() => changePage("Shipments")}
              title="Search shipments"
            >
              <Search />
            </button>

            <button
              className="icon-button notification"
              type="button"
              title="Notifications"
            >
              <Bell />
              <span></span>
            </button>

            <div className="avatar">AG</div>
          </div>
        </header>

        {/* PAGE CONTENT */}

        <section className="dashboard-content">
          {activePage === "Overview" && <OverviewPage />}

          {activePage === "Shipments" && <ShipmentsPage />}

          {activePage === "Regional Intelligence" && (
            <RegionalPage />
          )}

          {activePage === "AI Predictions" && (
            <>
              <div className="welcome-section">
                <div>
                  <p className="eyebrow">
                    MACHINE LEARNING
                  </p>

                  <h1>AI Predictions</h1>

                  <p className="subtitle">
                    Predict the delivery risk of individual
                    shipments using the trained Random Forest model.
                  </p>
                </div>

                <BrainCircuit
                  className="purple-icon"
                  size={30}
                />
              </div>

              <PredictionLab />
            </>
          )}

          {activePage === "Analytics" && <AnalyticsPage />}

          {activePage === "Settings" && <SettingsPage />}

          <footer>
            ATMOGRAPH 2.0 · SUPPLY CHAIN INTELLIGENCE
          </footer>
        </section>
      </main>
    </div>
  );
}

export default App;