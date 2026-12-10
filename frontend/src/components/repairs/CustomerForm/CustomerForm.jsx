import { useEffect, useState } from "react";
import { Check, Phone, Search, UserCheck, UserPlus } from "lucide-react";
import { useDebounce } from "../../../hooks/useDebounce";
import { useCustomers } from "../../../hooks/useCustomers";
import { normalizePhone } from "../../../utils/normalizePhone";
import { Input } from "../../common/Input/Input";
import { Button } from "../../common/Button/Button";
import "./CustomerForm.css";

export function CustomerForm({
  selectedCustomer,
  onSelectCustomer,
  onClearCustomer,
  customerFields,
  onChangeField,
  errors = {},
}) {
  const [phoneLookup, setPhoneLookup] = useState("");
  const debouncedLookup = useDebounce(phoneLookup, 300);

  const lookupText = debouncedLookup.trim();
  const activeQuery = (lookupText || customerFields.phone || "").trim();
  const hasLetters = /[a-zA-Z]/.test(activeQuery);
  const digitCount = normalizePhone(activeQuery).length;
  const shouldSearch =
    !selectedCustomer && ((hasLetters && activeQuery.length >= 2) || digitCount >= 4);

  const { data: matchesData, isFetching } = useCustomers(
    { search: activeQuery, page: 1, page_size: 5 },
    { enabled: shouldSearch }
  );

  const matches = matchesData?.items || [];

  useEffect(() => {
    if (selectedCustomer) {
      setPhoneLookup("");
    }
  }, [selectedCustomer]);

  if (selectedCustomer) {
    return (
      <div className="nanu-selected-customer">
        <div className="nanu-selected-customer__info">
          <div className="nanu-selected-customer__badge">
            <UserCheck size={18} />
            <span>Existing Customer Selected</span>
          </div>
          <h4 className="nanu-selected-customer__name">{selectedCustomer.full_name}</h4>
          <p className="nanu-selected-customer__meta">
            Phone: {selectedCustomer.phone}
            {selectedCustomer.alternate_phone ? ` • Alt: ${selectedCustomer.alternate_phone}` : ""}
            {selectedCustomer.address ? ` • ${selectedCustomer.address}` : ""}
          </p>
          <p className="nanu-selected-customer__stats">
            Past Repairs: <strong>{selectedCustomer.repair_count || 0}</strong>
          </p>
        </div>
        <Button variant="secondary" size="sm" onClick={onClearCustomer} icon={<UserPlus size={15} />}>
          Change / New Customer
        </Button>
      </div>
    );
  }

  return (
    <div className="nanu-customer-form">
      <div className="nanu-customer-lookup">
        <Input
          label="Quick Find Existing Customer (Phone or Name)"
          value={phoneLookup}
          onChange={(e) => setPhoneLookup(e.target.value)}
          placeholder="Type mobile number or customer name..."
          leftIcon={<Search size={16} />}
          hint="If the customer has visited before, click their card below to reuse details."
        />

        {shouldSearch && (isFetching || matches.length > 0 || lookupText.length >= 2) && (
          <div className="nanu-customer-matches">
            {isFetching ? (
              <div className="nanu-customer-matches__status">Searching customers...</div>
            ) : matches.length === 0 ? (
              <div className="nanu-customer-matches__status">No matching customer found. Enter details below to add new.</div>
            ) : (
              matches.map((c) => (
                <button
                  key={c.id}
                  type="button"
                  className="nanu-customer-match-item"
                  onClick={() => onSelectCustomer(c)}
                >
                  <div>
                    <strong>{c.full_name}</strong>
                    <span className="nanu-customer-match-phone">
                      <Phone size={13} /> {c.phone}
                    </span>
                  </div>
                  <span className="nanu-customer-match-pick">
                    <Check size={14} /> Reuse
                  </span>
                </button>
              ))
            )}
          </div>
        )}
      </div>

      <div className="grid-2">
        <Input
          label="Customer Full Name"
          required
          value={customerFields.full_name}
          onChange={(e) => onChangeField("full_name", e.target.value)}
          placeholder="e.g. Rajesh Verma"
          error={errors.full_name}
        />
        <Input
          label="Primary Mobile Number"
          required
          type="tel"
          value={customerFields.phone}
          onChange={(e) => onChangeField("phone", e.target.value)}
          placeholder="10-digit mobile number"
          error={errors.phone}
        />
        <Input
          label="Alternate Mobile Number (Optional)"
          type="tel"
          value={customerFields.alternate_phone}
          onChange={(e) => onChangeField("alternate_phone", e.target.value)}
          placeholder="Optional backup number"
          error={errors.alternate_phone}
        />
        <Input
          label="Address (Optional)"
          value={customerFields.address}
          onChange={(e) => onChangeField("address", e.target.value)}
          placeholder="Area / street in Kanpur"
        />
      </div>
    </div>
  );
}
