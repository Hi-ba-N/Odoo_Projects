/** @odoo-module */
import { Interaction } from "@web/public/interaction";
import { registry } from "@web/core/registry";
import { rpc } from "@web/core/network/rpc";

export class DentalClinic extends Interaction {
    static selector = '#appointment_form';
    setup() {
        this.specialisedEl = this.el.querySelector('#specialised_id');
        this.doctorEl = this.el.querySelector('#doctor_id');
        this.timeShiftEl = this.el.querySelector('#time_shift');
        this.patientEl = this.el.querySelector('#patient_id');
        this.phoneEl = this.el.querySelector('#phone');
        this.ageEl = this.el.querySelector('#age');
        
        // Populate specialisations manually from JSON string to bypass QWeb issues
        const specJsonEl = this.el.querySelector('#specialised_json_data');
        if (specJsonEl && specJsonEl.value && this.specialisedEl) {
            try {
                const specs = JSON.parse(specJsonEl.value);
                specs.forEach(spec => {
                    const option = document.createElement('option');
                    option.value = spec.id;
                    option.textContent = spec.name;
                    this.specialisedEl.appendChild(option);
                });
            } catch {
                // Ignore malformed JSON in specialisations data
            }
        }

        if (this.specialisedEl && window.$) {
            $(this.specialisedEl).on('change', this._onSpecialisedChange.bind(this));
        } else if (this.specialisedEl) {
            this.specialisedEl.addEventListener('change', this._onSpecialisedChange.bind(this));
        }
        
        if (this.doctorEl && window.$) {
            $(this.doctorEl).on('change', this._onDoctorChange.bind(this));
        } else if (this.doctorEl) {
            this.doctorEl.addEventListener('change', this._onDoctorChange.bind(this));
        }
        
        if (this.patientEl && window.$) {
            $(this.patientEl).on('change', this._onPatientChange.bind(this));
        } else if (this.patientEl) {
            this.patientEl.addEventListener('change', this._onPatientChange.bind(this));
        }
    }

    async _onSpecialisedChange() {
        const specialised_id = this.specialisedEl.value;

        // Reset dependent dropdowns
        if (this.doctorEl) {
            this.doctorEl.innerHTML = '<option value="">Select Doctor</option>';
        }
        if (this.timeShiftEl) {
            this.timeShiftEl.innerHTML = '<option value="">Select Appointment Time</option>';
        }

        if (!specialised_id) return;

        try {
            const records = await rpc("/specialised_doctors", {
                specialised_id: specialised_id,
            });
            records.forEach((record) => {
                if (this.doctorEl) {
                    const option = document.createElement('option');
                    option.value = record.id;
                    option.textContent = record.name;
                    this.doctorEl.appendChild(option);
                }
            });
        } catch {
            if (this.doctorEl) {
                this.doctorEl.innerHTML = '<option value="">Select Doctor</option>';
            }
        }
    }

    async _onDoctorChange() {
        if (!this.doctorEl) return;
        const doctor_id = this.doctorEl.value;

        // Reset time shift dropdown
        if (this.timeShiftEl) {
            this.timeShiftEl.innerHTML = '<option value="">Select Appointment Time</option>';
        }

        if (!doctor_id) return;

        try {
            const records = await rpc("/doctors_shifts", {
                doctor_id: doctor_id,
            });
            records.forEach((record) => {
                if (this.timeShiftEl) {
                    const option = document.createElement('option');
                    option.value = record.id;
                    option.textContent = record.name;
                    this.timeShiftEl.appendChild(option);
                }
            });
        } catch {
            if (this.timeShiftEl) {
                this.timeShiftEl.innerHTML = '<option value="">Select Appointment Time</option>';
            }
        }
    }

    async _onPatientChange() {
        if (!this.patientEl) return;
        const patient_id = this.patientEl.value;

        if (!patient_id) return;

        try {
            const result = await rpc("/patient_details", {
                patient_id: patient_id,
            });
            if (result && result.length) {
                if (this.phoneEl) this.phoneEl.value = result[0].phone || '';
                if (this.ageEl) this.ageEl.value = result[0].patient_age || '';
            }
        } catch {
            if (this.phoneEl) this.phoneEl.value = '';
            if (this.ageEl) this.ageEl.value = '';
        }
    }
}

registry.category("public.interactions").add("dental_clinical_management.dental_clinic", DentalClinic);